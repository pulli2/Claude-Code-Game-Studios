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
        radstaender(H, 11.2, .45, z, 5, 0)
    for x in (13.4, 17.6):
        holzbank(H, at(x, -3.55, z, math.pi), 2.0, False, 3)
        blumentrog(H, x, -3.0, z, 2.0)
    abfalltrio(H, 15.5, -3.55, z)
    s = H.z("schilder")
    sign(s, .15, -2.35, z + 3.35, 0, [("icon", "pfeil", 0), ("text", "GLEIS 1 + 2", "schild_gelb")], .34, True, .9)
    for x in (-6.2, -2.0, 9.6, 15.0, 19.4):                              # Licht unter dem Bahnsteig
        for y in (-2.9, 2.9):
            s.rbox((x, y, -.985), (.9, .16, .05), "leucht_linie", .01, 1)
            H.lampe(x, y, -1.1, .9, 8.0)


def blumentrog(H, x, y, z, l=1.6, farbe="halt_akzent", rz=0):
    """Länglicher Pflanztrog mit dichtem Blütenbeet; Seitenflächen in der Kennfarbe."""
    T = at(x, y, z, rz)
    def netz():
        q = Netz()
        for e in (-1, 1):
            q.rbox((0, e * .19, .24), (l, .025, .44), farbe, .008, 2)
            q.rbox((e * (l / 2 - .0125), 0, .24), (.025, .36, .44), farbe, .008, 2)
            q.rbox((0, e * .19, .465), (l + .04, .05, .025), "halt_leimholz", .006, 1)
            q.rbox((e * (l / 2 - .01), 0, .465), (.05, .38, .025), "halt_leimholz", .006, 1)
        q.flat([(-l / 2, -.18, .42), (l / 2, -.18, .42), (l / 2, .18, .42), (-l / 2, .18, .42)], "erde", n=(0, 0, 1))
        for e in (-1, 1):
            q.rbox((e * (l / 2 - .15), 0, .012), (.08, .34, .024), "gummi", .004, 1)
        return q
    H.viel(f"trog_{farbe}_{round(l * 10)}", netz, T)
    r = random.Random(int(x * 7 + y * 31))
    n = round(l / .27)
    fa = ("bluete_rot", "bluete_gelb", "bluete_weiss", "bluete_rosa", "bluete_lila", "bluete_orange")
    a = r.randrange(6)
    for i in range(n):
        m = fa[(a + (i // 2) * 2) % 6]
        H.viel("staude_" + m, lambda m=m: staude(m), T @ at(-l / 2 + (i + .5) * l / n, r.uniform(-.03, .03), .40, r.uniform(0, 6)))
    wand_T(H, T, -l / 2, -.21, 0, l / 2, .21, .5)


def staude(m):
    """Buschige Balkonpflanze: Blattwerk und offene Blüten."""
    r = random.Random(m)
    q = Netz()
    for i in range(46):
        a, k = r.uniform(0, TAU), math.sqrt(r.random())
        f = np.array([.05 * math.cos(a), .05 * math.sin(a), 0])
        p = np.array([.17 * k * math.cos(a), .17 * k * math.sin(a), .10 + .15 * (1 - k * k) + r.uniform(-.03, .03)])
        d = p - f
        d /= np.linalg.norm(d)
        s = np.cross(d, [0, 0, 1])
        s /= max(np.linalg.norm(s), 1e-6)
        L, b = r.uniform(.05, .08), r.uniform(.016, .024)
        v = np.array([math.cos(a) * .8, math.sin(a) * .8, .45])
        v /= np.linalg.norm(v)
        for o in (1, -1):
            q.flat([tuple(p), tuple(p + v * L * .5 - s * b), tuple(p + v * L), tuple(p + v * L * .5 + s * b)], "stiel_gruen", n=tuple(o * np.cross(s, v)))
        if i % 3 == 0:
            q.tube([f, p], .002, "stiel_gruen", 4, False)
    for i in range(13):
        a, k = i * 2.4, math.sqrt((i + .5) / 13)
        p = np.array([.165 * k * math.cos(a), .165 * k * math.sin(a), .20 + .09 * (1 - k * k) + r.uniform(-.015, .02)])
        d = np.array([p[0], p[1], .16])
        d /= np.linalg.norm(d)
        M = frame(p, np.cross([0, 1, 0], d) if abs(d[1]) < .9 else [1, 0, 0], d)
        for n, L, t in ((6, .034, .30), (5, .022, .85)):
            for j in range(n):
                g = j * TAU / n + t
                c, e = math.cos(g), math.sin(g)
                sp = np.array([L * math.cos(t) * c, L * math.cos(t) * e, L * math.sin(t)])
                w = np.array([-e, c, 0]) * L * .42
                mi = sp * .6
                for o in (1, -1):
                    q.add(Netz().flat([(0, 0, 0), tuple(mi - w), tuple(sp), tuple(mi + w)], m, n=(-c * .3 * o, -e * .3 * o, o)), M)
        q.add(Netz().revolve([(.007, 0), (.005, .007), (.0005, .009)], "bluete_gelb" if m != "bluete_gelb" else "bluete_orange", 8, "z"), M)
    return q


def steigschmuck(H, motive):
    """Blumentröge, Reiseplakate und Farbfelder beleben den Bahnsteig."""
    for x in (-28.6, 28.9):
        blumentrog(H, x, 0, 0, 2.4, rz=HALF)
    for x in (-24.2, 21.3 + 2.9):
        blumentrog(H, x, 0, 0, 1.6, rz=HALF) if x < 0 else None
    for i, x in enumerate((-19.95, -14.85)):                             # Plakate auf den Stirnseiten des Wartehauses
        pass
    b = H.z("schilder")
    for i, x in enumerate((-6.9, 3.0)):                                  # freistehende Schaukästen
        b.rbox((x, 0, 1.13), (.10, 1.22, 1.72), "bahn_stahl", .015, 2)
        for e in (-.45, .45):
            b.rbox((x, e, .14), (.07, .07, .28), "bahn_stahl", .008, 1), b.rbox((x, e, .008), (.18, .18, .016), "bahn_stahl", .004, 1)
        for s, rz in ((1, HALF), (-1, -HALF)):
            plakat(H, x + s * .05, 0, 1.13, rz, motive[(i * 2 + (s > 0)) % len(motive)], .92, 1.32)
        H.wand(x - .14, -.62, 0, x + .14, .62, 2.0)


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
    vorplatz(H, "halt_welle")
    h = dach_strand(H)
    steigmoebel(H, h, None)
    steigschmuck(H, ("nizza", "bretagne", "provence", "alpen"))
    fassadenname(H)
    pavillon(H, "halt_bretter_weiss", "bruchstein", "wand_weiss", "halt_fliese_strand", "halt_latten", "halt_akzent")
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
    for i, (x, y, r) in enumerate(((-6.6, -3.3, .25), (-5.5, 3.5, math.pi + .15), (-6.9, 3.4, math.pi - .2))):
        m = ("halt_markise", "markise_gelb")[i % 2]
        H.viel("liege_" + m, lambda m=m: liegestuhl(m), at(x, y, z, r))
        merke(H, "sitze", p=at(x, y, z, r)[:3, :3] @ np.array([0, -.06, .33]) + np.array([x, y, z]), dreh=round(math.degrees(r), 1))
        H.wand(x - .3, y - .3, z, x + .3, y + .3, z + .28)
    for x, y in ((21.0, .9), (20.9, -1.0), (8.6, -3.7), (8.9, 3.6)):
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
    fensterbank(H, b, z, "strand")
    wimpel(H, b, z)
    tafel_steller(H, -7.35, -1.9, z, HALF, ["Strandladen", "Eis und Limo", "Badesachen", "Surfkurse"])
    postkarten(H, -8.75, 1.95, z, .4)
    tafelwand(H, -20.76, .0, z + 2.15, HALF, 1.7, 1.2, [("Limonade", "2,80"), ("Eiskaffee", "3,90"), ("Waffel", "3,50"), ("Badetuch", "14,00"), ("Surfkurs", "45,00")], "Heute am Strand")
    for i, (x, m) in enumerate(((-18.8, "dose_rot"), (-15.8, "halt_akzent"), (-12.7, "dose_gelb"))):
        H.viel("ring_" + m, lambda m=m: schwimmring(m), at(x, -.9 + i * .5, z + 2.45, .4 * i))
        b.tube([(x, -.9 + i * .5, z + 2.84), (x, -.9 + i * .5, z + 3.0)], .004, "seil", 5)


def fensterbank(H, b, z, art):
    """Auslage hinter den Fenstern: niedrige Truhen an der Südwand mit Ware."""
    for k in range(3):
        x = -18.0 + k * 3.07
        b.rbox((x, -2.27, z + .24), (2.3, .40, .46), "halt_leimholz" if art != "flug" else "schild_weiss_matt", .012, 2)
        b.rbox((x, -2.27, z + .485), (2.36, .44, .03), "halt_akzent", .008, 1)
        H.wand(x - 1.15, -2.48, z, x + 1.15, -2.07, z + .5)
        for i in range(6):
            T = at(x - .95 + i * .38, -2.27, z + .50)
            j = (i + k * 2) % 6
            if art == "strand":
                if j in (0, 3):
                    H.viel("ball", ball, T @ at(0, 0, 0, i, .3))
                elif j in (1, 4):
                    m = ("dose_gelb", "dose_blau", "halt_akzent")[(i + k) % 3]
                    H.viel("eimer_" + m, lambda m=m: eimer(m), T)
                else:
                    m = ("halt_markise", "markise_gelb", "stoff_rot", "stoff_sterne")[(i + k) % 4]
                    H.viel("handtuch_" + m, lambda m=m: handtuch(m), T @ at(rz=HALF, s=.85))
            elif art == "stadt":
                if j in (0, 2, 4):
                    [b.add(druck((i * 5 + k * 7 + e) % 24, "heft"), T @ at(0, 0, 0, .1 * (i - 3) + e * math.pi) @ at(0, -.035, 0, 0, -.12)) for e in (0, 1)]
                elif j == 5:
                    H.viel("strauss_bluete_gelb", lambda: strauss("bluete_gelb"), T @ at(s=.75))
                else:
                    b.add(schachtel((i + k * 3) % 12), T)
            else:
                m = ("koffer_blau", "koffer_rot", "koffer_gelb", "koffer_a")[(i + k) % 4]
                H.viel("koffer_" + m, lambda m=m: suitcase(mat=m), T @ at(0, 0, 0, .15 * (-1) ** i, s=.62 if i % 2 else .8)) if i % 2 == 0 else b.add(schachtel((i + k * 2) % 12), T)


def wimpel(H, b, z):
    """Bunte Wimpelketten unter der Decke."""
    fa = ("dose_rot", "halt_membran", "halt_akzent", "dose_gelb")
    for s, (y0, y1) in enumerate(((-2.35, 2.35), (2.35, -2.35), (-2.35, 2.35))):
        x0, x1 = -20.4 + s * 4.0, -16.6 + s * 4.0
        P = [np.array([x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z + 2.92 - 1.4 * u * (1 - u)]) for u in np.linspace(0, 1, 17)]
        b.tube([tuple(p) for p in P], .003, "seil", 4)
        for i in range(16):
            p, q = P[i], P[i + 1]
            m = (p + q) / 2 + (0, 0, -.20)
            n = np.cross(q - p, (0, 0, 1))
            for o in (1, -1):
                b.flat([tuple(p + (q - p) * .08), tuple(q - (q - p) * .08), tuple(m)], fa[i % 4], n=tuple(o * n))


def postkarten(H, x, y, z, rz):
    """Drehständer mit Ansichtskarten."""
    b = H.z("postkarten")
    T = at(x, y, z, rz)
    q = Netz().revolve([(.21, 0), (.21, .02), (.03, .04), (.018, .06), (.018, 1.62), (.03, 1.64), (.0005, 1.67)], "bahn_stahl", 20, "z")
    b.add(q, T)
    for f in range(4):
        M = T @ at(0, 0, 0, f * HALF)
        for k in range(5):
            zz = .55 + k * .215
            b.add(Netz().rbox((0, -.135, zz - .02), (.27, .035, .012), "bahn_stahl", .003, 1), M)
            for e in (-1, 1):
                b.add(druck((f * 7 + k * 5 + (e > 0) * 3) % 24, "buch", .004), M @ at(e * .066, -.135, zz - .01, 0, -.12) @ at(s=.62))
    wand_T(H, T, -.2, -.2, 0, .2, .2, 1.65)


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
    bahnsteig(H, "halt_terrazzo_rot")
    hochbau(H, "bahn_gruen", "halt_beton")
    vorplatz(H, "halt_wuerfel")
    h = dach_stadt(H)
    steigmoebel(H, h, None)
    steigschmuck(H, ("paris", "elsass", "bordeaux", "normandie"))
    fassadenname(H)
    pavillon(H, "halt_klinker", "granit", "wand_creme", "halt_fliese_stadt", "decke_bretter")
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
    blumenstand(H, "kiosk", -6.6, -3.3, z, 0, 2.2, 3, 4)
    blumenstand(H, "kiosk", -6.6, 3.3, z, math.pi, 2.2, 3, 7)
    tafel_steller(H, -7.3, -1.75, z, HALF, ["Kaffee", "frisch geröstet", "Croissant 1,80", "Blumen 6,00"])
    postkarten(H, -8.75, 1.75, z, .4)
    fensterbank(H, b, z, "stadt")
    for x, y, n in ((20.6, 0, "paris"),):
        werbesaeule(H, x, y, z, n)
    for x, y in ((8.6, -3.7), (8.9, 3.6)):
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
    bahnsteig(H, "halt_terrazzo")
    hochbau(H, "halt_weiss_glatt", "halt_weiss_glatt")
    vorplatz(H, "halt_wuerfel")
    h = dach_flug(H)
    steigmoebel(H, h, None)
    steigschmuck(H, ("nizza", "alpen", "paris", "provence"))
    fassadenname(H)
    pavillon(H, "halt_weiss_glatt", "granit", "wand_weiss", "halt_terrazzo", "kabine_decke", "lack_anthrazit")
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
    schliessfach(H, 0, 20.9, .0, HALF, 4, z)
    postkarten(H, -8.75, 1.75, z, .4)
    fensterbank(H, b, z, "flug")
    for x, y in ((8.6, -3.7), (-6.6, -3.5), (-6.6, 3.5)):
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
    arten = sys.argv[2:] or ["strand", "stadt", "flughafen", "berg", "berghaus", "strecke"]
    if len(arten) > 1:                                                   # jede Bauart in eigenem Lauf, sonst mischen sich die Farben
        import subprocess
        for a in arten:
            subprocess.run([sys.executable, __file__, ziel, a], check=True)
        sys.exit()
    a = arten[0]
    H = Bau("halt_" + a)
    if a in ("berg", "berghaus", "strecke"):
        import haltberg
        import haltstrecke
        {"berg": haltberg.berg, "berghaus": haltberg.berghaus, "strecke": haltstrecke.strecke}[a](H)
    else:
        farben({"strand": {"bahn_gruen": "halt_weiss", "bronze": "halt_weiss", "bahn_stahl": "halt_stahl_hell", "eiche_dunkel": "halt_leimholz"},
                "stadt": {"bronze": "lack_anthrazit", "bahn_gruen": "halt_gruen"},
                "flughafen": {"bahn_gruen": "halt_weiss_glatt", "bronze": "flug_metall", "bahn_stahl": "halt_stahl_hell", "messing": "flug_metall"}}[a])
        {"strand": strand, "stadt": stadt, "flughafen": flughafen}[a](H)
    H.fertig(ziel, "halt_" + a)
