"""Kleine Bahnhöfe: vier Bauarten als eigene, versetzbare Modelle.

Aufruf: python haltepunkt.py <zielordner> [strand stadt flughafen berg strecke]  ->  halt_<art>.glb und .json
Den Namen der Station und die Kennfarbe (Material halt_akzent) setzt Godot je Station ein.
"""
from haltbau import *  # noqa: F401,F403

HX0, HX1, HY = 33.0, 47.0, 10.0                                          # Bergstation: Empfangshaus am Gleisende


def aussenmoebel(H, z=STR, raeder=True):
    """Automaten, Stele, Bänke und Räder auf der Insel unter dem Bahnsteig."""
    fahrkartenautomat(H, 0, -7.72, 2.0, HALF, z)
    fahrkartenautomat(H, 2, -7.72, -2.0, HALF, z)
    stele(H, 1.95, -2.9, z, 0)
    if raeder:
        radstaender(H, 11.0, .35, z, 6, 0)
    for x in (12.0 + 2.6, 18.0):
        holzbank(H, at(x, -3.75, z), 2.0, False, 3)
    abfalltrio(H, 16.3, -3.8, z)
    s = H.z("schilder")
    sign(s, .15, -2.35, z + 3.35, 0, [("icon", "pfeil", 0), ("text", "GLEIS 1 + 2", "schild_gelb")], .34, True, .9)
    for x in (-2.0, 9.6, 15.0, 21.0, 27.0):                              # Licht unter dem Bahnsteig
        for y in (-2.9, 2.9):
            s.rbox((x, y, -.985), (.9, .16, .05), "leucht_linie", .01, 1)
            H.lampe(x, y, -1.1, .9, 8.0)


def fassadenname(H):
    """Große Buchstaben am Randträger, zur Straße lesbar."""
    b = H.z("schilder")
    for s, rz in ((-1, 0), (1, math.pi)):
        T = at(-14.5, s * (BP + .035), -.66, rz)
        b.add(Netz().rbox((0, 0, 0), (9.4, .05, .60), "halt_akzent", .012, 2), T)
        stadtname(H, "{HALT}", "BebasNeue", .50, "schild_weiss", T @ at(0, -.028, -.175), .02, breite=8.9, space=.05)


# ---- Strand ------------------------------------------------------------------------------------------------------------------------------
def strand(H):
    bahnsteig(H, "halt_deck")
    hochbau(H, "halt_weiss", "halt_beton", "platz_granit")
    vorplatz(H)
    h = dach_strand(H)
    steigmoebel(H, h, None)
    fassadenname(H)
    pavillon(H, "halt_bretter_weiss", "bruchstein", "wand_weiss", "halt_deck", "lamelle_holz", "halt_akzent")
    aussenmoebel(H)
    z = STR
    b = H.z("strandladen")
    # Außen: Name, Markise, Surfbretter, Liegestühle
    for s, rz in ((-1, 0), (1, math.pi)):
        T = at(-14.5, s * 2.72, z + 2.92, rz)
        text(b, "Strandladen", "Lobster", .42, "schriftgold", T @ at(0, -.02, -.12), .03)
        for k in range(4):                                              # Markisen über den Fenstern
            x = -19.1 + k * 3.07 if s < 0 else -9.9 - k * 3.07
            M = at(x, s * 2.70, z + 2.72, rz)
            n = 10
            for j in range(n):
                u0, u1 = -1.35 + 2.7 * j / n, -1.35 + 2.7 * (j + 1) / n
                m = "halt_markise" if j % 2 else "stoff_weiss"
                for o, up in ((0, 1), (-.008, -1)):
                    b.add(Netz().flat([(u0, 0, o), (u1, 0, o), (u1, -.95, -.42 + o), (u0, -.95, -.42 + o)], m, n=(0, -.4 * up, up)), M)
                b.add(Netz().rbox(((u0 + u1) / 2, -.955, -.49), (.268, .008, .15), m, .003, 1), M)
            b.add(Netz().tube([(-1.36, -.95, -.425), (1.36, -.95, -.425)], .014, "halt_weiss", 8), M)
            for e in (-1.34, 1.34):
                b.add(Netz().tube([(e, 0, -.40), (e, -.95, -.43)], .012, "halt_weiss", 8), M)
    for i, (m, c) in enumerate((("halt_akzent", "halt_membran"), ("dose_gelb", "halt_leimholz"), ("dose_rot", "halt_membran"), ("lack_blau", "schild_gelb_matt"))):
        H.viel(f"surf_{i}", lambda m=m, c=c: surfbrett(m, c), at(-21.42, -1.6 + i * .78, z + .06, -HALF, .06))
    b.rbox((-21.5, -.42, z + .06), (.46, 3.3, .12), "halt_leimholz", .015), b.rbox((-21.26, -.42, z + 1.25), (.08, 3.3, .08), "halt_leimholz", .015)
    H.wand(-21.75, -2.1, z, -21.0, 1.3, z + 2.1)
    for i, (x, y, r) in enumerate(((-26.2, -2.6, .25), (-24.7, -2.5, -.15), (-26.3, 2.5, math.pi - .2), (-24.8, 2.6, math.pi + .25))):
        m = ("halt_markise", "markise_gelb")[i % 2]
        H.viel("liege_" + m, lambda m=m: liegestuhl(m), at(x, y, z, r))
        merke(H, "sitze", p=at(x, y, z, r)[:3, :3] @ np.array([0, -.06, .33]) + np.array([x, y, z]), dreh=round(math.degrees(r), 1))
        H.wand(x - .3, y - .3, z, x + .3, y + .3, z + .28)
    for x, y in ((-28.7, 0), (-23.6, 0), (23.0, 1.8), (28.6, 0), (25.6, -2.0)):
        pflanzkuebel(H, x, y, z)
    # Innen
    regalwand(H, b, at(-14.6, 2.46, z, 0), 9.6, 1)
    gondola(H, -17.6, .1, z, 0, 2.4, 1.4, "schoko", 3, True, "strandladen")
    for i, x in enumerate((-14.4, -13.0)):                              # Tische mit Badesachen
        tisch(H, b, x, -.1, z, 1.15, .9)
        for j in range(4):
            H.viel("handtuch_" + ("halt_markise", "markise_gelb", "stoff_rot", "stoff_sterne")[(i + j) % 4], lambda m=("halt_markise", "markise_gelb", "stoff_rot", "stoff_sterne")[(i + j) % 4]: handtuch(m), at(x - .27 + (j % 2) * .52, -.32 + (j // 2) * .22, z + .762, HALF))
        for j in range(3):
            H.viel("eimer_" + ("dose_gelb", "dose_blau", "halt_akzent")[j], lambda m=("dose_gelb", "dose_blau", "halt_akzent")[j]: eimer(m), at(x - .36 + j * .34, .18, z + .762, j))
    counter(H, "strandladen", -10.2, 1.55, z, 0, 2.3, .7, 1.05, "halt_bretter_weiss", "halt_leimholz")
    H.ding("CashRegister_01", -9.7, 1.55, z + 1.075, 0, scale=.75, solid=False)
    vitrine(H, "strandladen", -19.75, -.1, z, HALF, 2.2, "brot")
    kuehltruhe(H, b, -9.95, -1.85, z)
    tafelwand(H, -20.76, .0, z + 2.15, HALF, 1.7, 1.2, [("Limonade", "2,80"), ("Eiskaffee", "3,90"), ("Waffel", "3,50"), ("Badetuch", "14,00"), ("Surfkurs", "45,00")], "Heute am Strand")
    for i, (x, m) in enumerate(((-18.8, "dose_rot"), (-15.8, "halt_akzent"), (-12.7, "dose_gelb"))):
        H.viel("ring_" + m, lambda m=m: schwimmring(m), at(x, -.9 + i * .5, z + 2.45, .4 * i))
        b.tube([(x, -.9 + i * .5, z + 2.84), (x, -.9 + i * .5, z + 3.0)], .004, "seil", 5)


def pflanzkuebel(H, x, y, z, r=.62):
    """Runder Betonkübel; die Pflanze stellt Godot hinein (Eintrag pflanzen)."""
    def netz():
        q = Netz()
        q.revolve([(r * .72, 0), (r * .98, .52), (r, .58), (r * .97, .62), (r * .88, .62), (r * .86, .54)], "platz_granit", 40, "z")
        q.revolve([(r * .87, .55), (.0005, .58)], "erde", 32, "z")
        return q
    H.viel("pflanzkuebel", netz, at(x, y, z))
    H.wand(x - r * .8, y - r * .8, z, x + r * .8, y + r * .8, z + .62)
    merke(H, "pflanzen", p=(x, y, z + .56), sorte="kuebel")


def tisch(H, b, x, y, z, w, d, h=.76, mat="halt_leimholz"):
    b.rbox((x, y, z + h - .02), (w, d, .04), mat, .008), b.rbox((x, y, z + .22), (w - .12, d - .12, .03), mat, .006)
    for e in (-1, 1):
        for f in (-1, 1):
            b.rbox((x + e * (w / 2 - .05), y + f * (d / 2 - .05), z + (h - .04) / 2), (.06, .06, h - .04), mat, .006, 1)
    H.wand(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h)


def kuehltruhe(H, b, x, y, z):
    """Eistruhe mit Glasdeckel und Eis am Stiel."""
    q = Netz()
    q.rbox((0, 0, .44), (1.5, .72, .80), "schild_weiss_matt", .05, 4), q.rbox((0, 0, .05), (1.42, .64, .10), "flug_dunkel", .01)
    q.rbox((0, -.363, .44), (1.36, .01, .56), "halt_akzent", .01, 2)
    text(q, "Glace & Eis", "Lobster", .27, "schrift_weiss", at(0, -.37, .36), 0)
    extrude(q, rrect(-.74, -.35, .74, .35, .04, 4), -.05, .02, "flug_metall", at(0, 0, .86, 0, -HALF), .006, holes=[rrect(-.66, -.28, .66, .28, .03, 4)])
    q.rbox((0, 0, .70), (1.34, .58, .02), "kabine_licht", .004, 1)
    for i in range(9):
        for j in range(4):
            m = ("dose_rot", "bluete_gelb", "bluete_rosa", "dose_blau", "gebaeck_b")[(i * 2 + j) % 5]
            q.add(Netz().rbox((0, 0, 0), (.085, .125, .028), m, .012, 2), at(-.56 + i * .14, -.21 + j * .14, .735, .12 * ((i + j) % 3 - 1)))
    b.add(q, at(x, y, z))
    H.z("strandladen_glas").add(Netz().rbox((0, 0, .882), (1.34, .58, .012), "glas_klar", .003, 1), at(x, y, z))
    H.wand(x - .75, y - .36, z, x + .75, y + .36, z + .88)


def regalwand(H, b, T, L, seed):
    """Wandregal mit Bällen, Eimern, Badetüchern, Büchern und Kartons; Blick nach -y."""
    T = np.asarray(T)
    q = Netz()
    q.rbox((0, -.015, 1.15), (L, .03, 2.3), "halt_leimholz", .004, 1)
    n = round(L / 1.2)
    for k in range(n + 1):
        q.rbox((-L / 2 + L * k / n, -.20, 1.15), (.035, .40, 2.3), "halt_leimholz", .005, 1)
    zs = (.10, .62, 1.12, 1.62)
    for zz in zs + (2.28,):
        q.rbox((0, -.20, zz), (L, .40, .035), "halt_leimholz", .005, 1)
    b.add(q, T)
    fa = ("halt_markise", "markise_gelb", "stoff_rot", "stoff_sterne")
    for k in range(n):
        x0 = -L / 2 + L * k / n
        for j, zz in enumerate(zs):
            a = (k * 3 + j * 2 + seed) % 5
            z = zz + .018
            if a == 0:
                for i in range(3):
                    H.viel("ball", ball, T @ at(x0 + .24 + i * .36, -.21, z, i, .3))
            elif a == 1:
                for i in range(5):
                    m = ("dose_gelb", "dose_blau", "halt_akzent")[(i + k) % 3]
                    H.viel("eimer_" + m, lambda m=m: eimer(m), T @ at(x0 + .16 + i * .22, -.21, z, i * 1.3))
            elif a == 2:
                for i in range(6):
                    m = fa[(i // 3 + k) % 4]
                    H.viel("handtuch_" + m, lambda m=m: handtuch(m), T @ at(x0 + .20 + (i % 3) * .33 + .06, -.21, z + (i // 3) * .15, HALF))
            elif a == 3:
                for i in range(9):
                    b.add(druck((i * 5 + k * 3 + j) % 24, "buch"), T @ at(x0 + .16 + i * .105, -.22, z, .55, 0))
            else:
                for i in range(3):
                    b.add(schachtel((i + k * 4 + j) % 12), T @ at(x0 + .22 + i * .36, -.22, z))
    wand_T(H, T, -L / 2, -.42, 0, L / 2, 0, 2.3)


# ---- Stadt -------------------------------------------------------------------------------------------------------------------------------
def stadt(H):
    bahnsteig(H, "boden_bahnsteig")
    hochbau(H, "bahn_gruen", "halt_beton")
    vorplatz(H, "platz_stein")
    h = dach_stadt(H)
    steigmoebel(H, h, None)
    fassadenname(H)
    pavillon(H, "halt_klinker", "granit", "wand_creme", "boden_terrazzo", "decke_bretter")
    aussenmoebel(H)
    z = STR
    b = H.z("kiosk")
    for s, rz in ((-1, 0), (1, math.pi)):
        T = at(-14.5, s * 2.73, z + 2.93, rz)
        b.add(Netz().rbox((0, 0, .03), (6.0, .06, .50), "halt_akzent", .01), T)
        text(b, "PRESSE  &  KAFFEE", "BebasNeue", .34, "leuchtweiss", T @ at(0, -.032, -.09), .012, space=.03)
    magazinwand(H, b, at(-15.4, 2.46, z), 6.6, 3)
    for i, x in enumerate((-17.4, -14.6)):
        gondola(H, x, .0, z, 0, 2.2, 1.4, ("heft", "schoko")[i], 5 + i, True, "kiosk")
    vitrine(H, "kiosk", -19.75, -.1, z, HALF, 2.4)
    counter(H, "kiosk", -20.45, .0, z, HALF, 2.6, .35, .95, "zug_nussbaum", "marmor_theke")
    coffee_machine(b, at(-20.42, .55, z + .97, HALF))
    tafelwand(H, -20.76, -.2, z + 2.15, HALF, 1.9, 1.15, [("Espresso", "2,20"), ("Cappuccino", "3,20"), ("Croissant", "1,80"), ("Brezel", "1,60"), ("Tageszeitung", "2,50")], "Kaffee & Gebäck")
    counter(H, "kiosk", -10.4, 1.65, z, 0, 2.2, .7, 1.05, "zug_nussbaum", "marmor_theke")
    H.ding("CashRegister_01", -9.9, 1.65, z + 1.075, 0, scale=.75, solid=False)
    vending(H, 2, -9.7, -2.02, z, math.pi)
    for x in (-12.6, -11.4):
        stehtisch(H, b, x, -1.55, z)
    for x, y, n in ((-23.4, 0, "paris"), (22.6, 0, "nizza")):
        werbesaeule(H, x, y, z, n)
    for x, y in ((-27.6, 0), (26.6, 1.6), (26.6, -1.6)):
        pflanzkuebel(H, x, y, z)


def stehtisch(H, b, x, y, z):
    b.revolve([(.26, 0), (.26, .02), (.04, .05), (.035, 1.04), (.10, 1.06)], "bahn_stahl", 24, "z", (x, y, z))
    b.revolve([(.0005, 1.06), (.34, 1.06), None, (.34, 1.06), (.35, 1.08), (.34, 1.10), None, (.34, 1.10), (.0005, 1.10)], "marmor_theke", 32, "z", (x, y, z))
    H.wand(x - .22, y - .22, z, x + .22, y + .22, z + 1.1)


def werbesaeule(H, x, y, z, motiv):
    """Freistehender Schaukasten mit Reiseplakat auf beiden Seiten."""
    b = H.z("schilder")
    b.rbox((x, y, z + 1.25), (.14, 1.32, 2.0), "bahn_stahl", .02, 2), b.rbox((x, y, z + .12), (.30, 1.1, .24), "bahn_stahl", .02, 1)
    for s, rz in ((1, HALF), (-1, -HALF)):
        plakat(H, x + s * .075, y, z + 1.27, rz, motiv, 1.05, 1.5)
    H.wand(x - .16, y - .68, z, x + .16, y + .68, z + 2.3)


# ---- Flughafen ----------------------------------------------------------------------------------------------------------------------------
def flughafen(H):
    bahnsteig(H, "granit_hell")
    hochbau(H, "halt_weiss_glatt", "halt_weiss_glatt")
    vorplatz(H, "platz_stein")
    h = dach_flug(H)
    steigmoebel(H, h, None)
    fassadenname(H)
    pavillon(H, "halt_weiss_glatt", "granit", "wand_weiss", "granit_hell", "kabine_decke", "lack_anthrazit")
    aussenmoebel(H, raeder=False)
    z = STR
    b = H.z("kiosk")
    for s, rz in ((-1, 0), (1, math.pi)):
        T = at(-14.5, s * 2.73, z + 2.93, rz)
        sign(b, *(T @ np.array([0, -.05, .02, 1]))[:3], rz, [("icon", "zug"), ("text", "REISEBEDARF & KAFFEE", "schild_gelb")], .46, False)
    kofferwand(H, b, at(-15.6, 2.46, z), 6.4)
    gondola(H, -17.2, -.0, z, 0, 2.4, 1.4, "duft", 8, True, "kiosk"), gondola(H, -14.2, -.0, z, 0, 2.4, 1.4, "schoko", 9, True, "kiosk")
    vitrine(H, "kiosk", -19.75, -.1, z, HALF, 2.4)
    counter(H, "kiosk", -20.45, .0, z, HALF, 2.6, .35, .95, "schild_weiss_matt", "marmor_theke")
    coffee_machine(b, at(-20.42, .55, z + .97, HALF))
    tafelwand(H, -20.76, -.2, z + 2.15, HALF, 1.9, 1.15, [("Espresso", "2,80"), ("Cappuccino", "3,90"), ("Sandwich", "5,50"), ("Reisekissen", "19,00"), ("Kofferanhänger", "6,00")], "Vor dem Abflug")
    counter(H, "kiosk", -10.4, 1.65, z, 0, 2.2, .7, 1.05, "schild_weiss_matt", "marmor_theke")
    H.ding("CashRegister_01", -9.9, 1.65, z + 1.075, 0, scale=.75, solid=False)
    vending(H, 2, -9.7, -2.02, z, math.pi)
    for i in range(5):                                                   # Gepäckwagen in der Reihe
        H.viel("gepaeckwagen", cart, at(11.4 + i * .42, 1.9, z, HALF))
    H.wand(10.9, 1.4, z, 14.0, 2.4, z + 1.0)
    schliessfach(H, 0, 22.2, .0, HALF, 5, z)
    for x, y in ((-24.0, 0), (-28.0, 0), (27.6, 0)):
        pflanzkuebel(H, x, y, z)
    s = H.z("schilder")
    sign(s, 2.0, 2.9, z + 3.3, 0, [("icon", "pfeil", 0), ("text", "TERMINAL", "schild_gelb"), ("text", "ABFLUG")], .40, True, .95)


def kofferwand(H, b, T, L):
    T = np.asarray(T)
    q = Netz().rbox((0, -.02, 1.2), (L, .04, 2.4), "zug_nussbaum", .004, 1)
    for zz in (.12, .92, 1.62, 2.30):
        q.rbox((0, -.25, zz), (L, .46, .04), "schild_weiss_matt", .006, 1)
        if zz > .2:
            q.rbox((0, -.44, zz - .025), (L - .1, .03, .012), "leucht_linie", .003, 1)
    b.add(q, T)
    ms = ("koffer_blau", "koffer_rot", "koffer_gelb", "koffer_a", "flug_dunkel")
    for j, (zz, s) in enumerate(((.14, 1.0), (.94, .82), (1.64, .78))):
        for i in range(int(L / .62)):
            m = ms[(i * 2 + j) % 5]
            if (i + j) % 5 == 4:
                H.viel("tasche_" + m, lambda m=m: duffel(m), T @ at(-L / 2 + .36 + i * .62, -.25, zz, .1, s=.92))
            else:
                H.viel("koffer_" + m, lambda m=m: suitcase(mat=m), T @ at(-L / 2 + .36 + i * .62, -.25, zz, .06 * (-1) ** i, s=s))
    wand_T(H, T, -L / 2, -.48, 0, L / 2, 0, 2.4)


if __name__ == "__main__":
    ziel = sys.argv[1]
    arten = sys.argv[2:] or ["strand", "stadt", "flughafen", "berg", "strecke"]
    if len(arten) > 1:                                                   # jede Bauart in eigenem Lauf, sonst mischen sich die Farben
        import subprocess
        for a in arten:
            subprocess.run([sys.executable, __file__, ziel, a], check=True)
        sys.exit()
    a = arten[0]
    H = Bau("halt_" + a)
    if a in ("berg", "strecke"):
        import haltberg
        import haltstrecke
        {"berg": haltberg.berg, "strecke": haltstrecke.strecke}[a](H)
    else:
        farben({"strand": {"bahn_gruen": "halt_weiss", "bronze": "halt_weiss", "bahn_stahl": "halt_stahl_hell", "eiche_dunkel": "halt_leimholz"},
                "stadt": {"bronze": "lack_anthrazit", "bahn_gruen": "halt_gruen"},
                "flughafen": {"bahn_gruen": "halt_weiss_glatt", "bronze": "flug_metall", "bahn_stahl": "halt_stahl_hell", "messing": "flug_metall"}}[a])
        {"strand": strand, "stadt": stadt, "flughafen": flughafen}[a](H)
    H.fertig(ziel, "halt_" + a)
