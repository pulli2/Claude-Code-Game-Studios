"""Gemeinsame Bauteile der kleinen Bahnhöfe: Hochbahnsteig, Dächer, Ladenpavillon, Fahrräder, Strand- und Wintersachen.

Koordinaten wie im Hauptbahnhof: x längs zum Gleis, z = 0 Bahnsteig, Schienenoberkante z = -0,76. Mittelbahnsteig 60 x 8 m,
Gleisachsen y = +-5,65. Bei den Hochbahnstationen liegt die Straße auf z = -7,26.
"""
from bahnbau import *  # noqa: F401,F403
from bahnhof import kuebel, plakat, magazinwand, wandbrett, tafelwand, topfpflanze, schiebetuer, taefer, schachtel  # noqa: F401
from gleishalle import noppen

STR, SOK, LP, BP, GLEIS = -7.26, -.76, 30.0, 4.0, 5.65
LOCH = [(-2.13, -1.05, .13, 1.18), (11.6, -1.36, 19.95, 1.36)]           # Aufzug, Treppe
XI = 22.0                                                                # halbe Länge der Insel: passt in ein Baufeld, Kreuzungen bleiben frei
RAHMEN = [-20.6, -14.8, -4.5, 7.0, 20.9]
SAEULEN = [-22.5, -12.5, -4.0, 3.5, 10.3, 21.6]


def farben(tausch):
    """Tauscht Materialnamen in allem, was danach gebaut wird: Jede Bauart bekommt ihre eigenen Lackfarben."""
    alt = Netz.mesh

    def mesh(self, name):
        neu = list(self.mats)
        self.mats = [tausch.get(m, m) for m in neu]
        r = alt(self, name)
        self.mats = neu
        return r
    Netz.mesh = mesh


def kasten_ohne(H, x0, y0, x1, y1, z0, z1, loecher):
    """Kollision einer Platte mit rechteckigen Löchern."""
    xs = sorted({x0, x1} | {v for q in loecher for v in (q[0], q[2])})
    for a, c in zip(xs[:-1], xs[1:]):
        m = (a + c) / 2
        ys = [y0] + [v for q in loecher if q[0] < m < q[2] for v in (q[1], q[3])] + [y1]
        for i in range(0, len(ys), 2):
            H.wand(a, ys[i], z0, c, ys[i + 1], z1)


# ---- Bahnsteig ------------------------------------------------------------------------------------------------------------
def bahnsteig(H, belag, kante="granit_hell", loecher=LOCH, unten=-.30):
    b, m = H.z("bau_steig"), H.z("bau_steig_mark")
    e = BP - .42
    R = [rechteck(*q) for q in loecher]
    b.flat([(-LP, -e, 0), (LP, -e, 0), (LP, e, 0), (-LP, e, 0)], belag, [[(x, y, 0) for x, y in r] for r in R], n=(0, 0, 1))
    if unten is not None:
        b.flat([(-LP, -BP, unten), (LP, -BP, unten), (LP, BP, unten), (-LP, BP, unten)], "sichtbeton", [[(x, y, unten) for x, y in r] for r in R], n=(0, 0, -1))
        for q in loecher:
            for (xa, ya), (xb, yb) in zip(rechteck(*q), rechteck(*q)[1:] + rechteck(*q)[:1]):
                n = np.array([(q[0] + q[2]) / 2 - (xa + xb) / 2, (q[1] + q[3]) / 2 - (ya + yb) / 2, 0])
                b.flat([(xa, ya, unten), (xb, yb, unten), (xb, yb, 0), (xa, ya, 0)], "sichtbeton", n=n)
        kasten_ohne(H, -LP, -BP, LP, BP, unten, 0, loecher)
    else:
        H.wand(-LP, -BP, -1.6, LP, BP, 0)
    stein = lambda: Netz().rbox((0, 0, -.09), (1.492, .50, .18), kante, .018, 2)
    for s in (-1, 1):
        y = s * BP
        for k in range(40):
            H.viel("bau_kantstein", stein, at(-LP + (k + .5) * 1.5, y - s * .17, 0))
        m.flat([(-LP, y - s * .62, .004), (LP, y - s * .62, .004), (LP, y - s * .72, .004), (-LP, y - s * .72, .004)], "schild_weiss_matt", n=(0, 0, 1))
        for k in range(50):
            H.viel("leitstreifen", noppen, at(-LP + .6 + k * 1.2, y - s * 1.02, .002))


def hochbau(H, stahl, saeule, treppe_mat="granit_hell", wange_mat="sichtbeton"):
    """Tragwerk unter dem Bahnsteig, Treppe, Aufzug, Geländer."""
    b = H.z("bau_tragwerk")
    for s in (-1, 1):                                                    # Randträger mit Stegblechen
        balken(b, (-LP, s * (BP - .10), -.66), (LP, s * (BP - .10), -.66), .26, .70, stahl, form="I", t=.03)
        for k in range(41):
            b.rbox((-LP + k * 1.5, s * (BP - .035), -.66), (.02, .10, .64), stahl, .004, 1)
        balken(b, (-LP, s * 1.75, -.60), (LP, s * 1.75, -.60), .22, .58, stahl, form="I", t=.025)
        b.rbox((s * LP, 0, -.62), (.12, 2 * BP, .66), stahl, .01, 1)
    for k in range(21):
        x = -LP + 1.5 + k * 2.85
        for s in (-1, 1):
            balken(b, (x, s * 1.8, -.52), (x, s * 3.8, -.52), .14, .36, stahl, form="I", t=.018)
        if not any(q[0] - .1 < x < q[2] + .1 for q in LOCH):
            balken(b, (x, -1.7, -.52), (x, 1.7, -.52), .14, .36, stahl, form="I", t=.018)
    def rahmen():
        q = Netz()
        wange(q, [(-7.75, -2.32), (-4.05, -2.32), (-3.85, -1.02), (3.85, -1.02), (4.05, -2.32), (7.75, -2.32), (7.75, -2.72), (4.4, -3.30), (2.3, -3.12), (0, -3.02), (-2.3, -3.12), (-4.4, -3.30), (-7.75, -2.72)], -.46, .46, saeule, .035)
        for s in (-1, 1):
            q.revolve([(.52, STR), (.52, STR + .10), None, (.46, STR + .10), (.44, STR + .5), (.36, -4.6), (.40, -3.8), (.62, -3.12)], saeule, 32, "z", (0, s * 3.25, 0))
            q.revolve([(.56, STR), (.56, STR + .05), (.50, STR + .12)], "bahn_stahl", 32, "z", (0, s * 3.25, 0))
            for u in (-.5, .5):
                q.rbox((0, s * (GLEIS + u * 1.5), -2.30), (.34, .34, .06), "gummi_band", .008, 1)      # Lager der Gleisträger
        return q
    for x in RAHMEN:
        H.viel("bau_rahmen", rahmen, at(x, 0, 0))
        for s in (-1, 1):
            H.wand(x - .36, s * 3.25 - .36, STR, x + .36, s * 3.25 + .36, -3.1)
    treppe(H, "treppe", at(4.0, 0, STR, -HALF), 2.4, -STR, 1.4, mat=treppe_mat, unten=wange_mat, teile=3)
    aufzug(H, "halt", -1.0, 0, STR, 0, 0, 1.9, 2.0)
    q = LOCH[1]
    for p0, p1 in (((q[0] - .06, q[1] - .06), (q[2], q[1] - .06)), ((q[0] - .06, q[3] + .06), (q[0] - .06, q[1] - .06)), ((q[2], q[3] + .06), (q[0] - .06, q[3] + .06))):
        glasgelaender(H, p0, p1, 0)
    for s in (-1, 1):
        glasgelaender(H, (s * (LP - .12), -BP + .5), (s * (LP - .12), BP - .5), 0)
    H.wand(4.6, -1.3, STR, 8.6, 1.3, STR + .6)                           # niemand läuft unter die ersten Stufen


def glasgelaender(H, p0, p1, z, h=1.1):
    railing(H.z("gelaender_glas"), p0, p1, z, h)
    L = math.dist(p0, p1)
    b = H.z("gelaender")
    for k in range(max(2, round(L / 1.6) + 1)):
        u = k / (max(2, round(L / 1.6) + 1) - 1)
        b.rbox((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z + h / 2), (.05, .05, h), "flug_metall", .008, 1)
    H.wand(min(p0[0], p1[0]) - .04, min(p0[1], p1[1]) - .04, z, max(p0[0], p1[0]) + .04, max(p0[1], p1[1]) + .04, z + 1.2)


def vorplatz(H, belag="platz_stein", rand="platz_granit"):
    """Insel unter dem Bahnsteig, 44 x 9,2 m, mit Bordstein."""
    b = H.z("bau_insel")
    X, Y = XI, 4.6
    b.flat([(x, y, STR) for x, y in rrect(-X + .3, -Y + .3, X - .3, Y - .3, 2.2, 8)], belag, n=(0, 0, 1))
    A, I = rrect(-X, -Y, X, Y, 2.5, 8), rrect(-X + .3, -Y + .3, X - .3, Y - .3, 2.2, 8)
    n = len(A)
    for k in range(n):
        j = (k + 1) % n
        b.flat([(*A[k], STR + .003), (*A[j], STR + .003), (*I[j], STR + .003), (*I[k], STR + .003)], rand, n=(0, 0, 1))
        m = (np.array(A[k]) + A[j]) / 2 - (np.array(I[k]) + I[j]) / 2
        b.flat([(*A[k], STR - .16), (*A[j], STR - .16), (*A[j], STR + .003), (*A[k], STR + .003)], rand, n=(*m, 0))
    H.wand(-X, -Y + 1.2, STR - .4, X, Y - 1.2, STR), H.wand(-X + 1.2, -Y, STR - .4, X - 1.2, Y, STR)


# ---- Ausstattung --------------------------------------------------------------------------------------------------------------
def namensschild(H, x, y, z, rz=0, w=3.0, h=.56, grund="halt_akzent", posten=True, unten=0.0):
    """Stationsname, beidseitig; der Text kommt in Godot dazu."""
    b = H.z("schilder")
    T = at(x, y, z, rz)
    b.add(Netz().rbox((0, 0, 0), (w, .07, h), grund, .02, 2), T)
    b.add(Netz().rbox((0, 0, 0), (w - .10, .074, h - .10), "schild_weiss_matt", .004, 1), T)
    b.add(Netz().rbox((0, 0, 0), (w - .13, .078, h - .13), grund, .004, 1), T)
    for r in (0, math.pi):
        stadtname(H, "{HALT}", "BebasNeue", h * .56, "schrift_weiss", T @ at(0, 0, 0, r) @ at(0, -.041, -h * .20), 0, breite=w - .34, space=.02)
    if posten:
        for e in (-1, 1):
            b.add(Netz().tube([(e * (w / 2 - .22), 0, unten - z), (e * (w / 2 - .22), 0, -h / 2 + .01)], .032, "bahn_stahl", 12), T)
            b.add(Netz().rbox((e * (w / 2 - .22), 0, unten - z + .01), (.18, .18, .02), "bahn_stahl", .004, 1), T)


def zugzeiger(H, k, x, haengt, rz=-HALF):
    """Zugzielanzeiger für beide Gleise, quer zum Bahnsteig, von beiden Seiten."""
    b = H.z("anzeiger")
    for g, y in ((1, 2.15), (2, -2.15)):
        b.rbox((x, y, 2.78), (.22, 1.66, .56), "flug_dunkel", .02, 2)
        for s, r in ((-1, -HALF), (1, HALF)):
            H.schirm(f"gleis_{g}_{k}{'a' if s < 0 else 'b'}", x + s * .113, y, 2.78, 1.56, .48, r, 0, False)
        for e in (-.6, .6):
            b.tube([(x, y + e, 3.05), (x, y + e, haengt(y + e))], .018, "bahn_stahl", 8)


def steigmoebel(H, haengt, decke):
    """Bänke, Wartehaus, Uhr, Schilder, Automaten, Raucherbereich auf dem Bahnsteig."""
    windschutz(H, -17.4, 0)
    for x in (-10.4, 1.9 + .0, 24.2 - 1.2):
        pass
    for x, r in ((-9.0, 0), (-9.0, math.pi), (7.2, 0), (7.2, math.pi)):
        holzbank(H, at(x, -.10 if r == 0 else .10, 0, r), 2.4, False, 4)
    namensschild(H, -9.0, 0, 1.95, w=3.0)
    namensschild(H, 7.2, 0, 1.95, w=3.0)
    namensschild(H, -26.2, 0, 1.95, w=3.0)
    zugzeiger(H, 0, -12.0, haengt), zugzeiger(H, 1, 9.0, haengt)
    bahnhofsuhr(H, "steig", 1.6, 0, 2.75, -HALF, .34, haengt(0) - 3.13)
    s = H.z("schilder")
    sign(s, 10.9, 0, 2.62, -HALF, [("icon", "pfeil", math.pi), ("text", "AUSGANG", "schild_gelb")], .34, True, haengt(0) - 2.8)
    abfalltrio(H, -6.1, 0, 0, HALF), abfalltrio(H, 22.4, .0, 0, HALF)
    raucherbereich(H, 0, 26.4, .25, 5.4, 3.0)
    fahrkartenautomat(H, 1, -13.3, -.02, HALF)
    vending(H, 1, -21.35, 0, 0, HALF)
    feuerkasten(H.z("schilder"), 20.55, 0, 1.2, HALF)


def fahrrad(lack="halt_akzent"):
    """Stadtrad, Länge entlang x, Vorderrad bei +x, steht auf z = 0."""
    q = Netz()
    R = .34
    hr, vr, tl, st, lk = np.array([-.52, 0, R]), np.array([.55, 0, R]), np.array([-.08, 0, .29]), np.array([-.24, 0, .86]), np.array([.36, 0, .90])
    for c in (hr, vr):
        ring = [(c[0] + (R - .020) * math.cos(t), 0, c[2] + (R - .020) * math.sin(t)) for t in np.linspace(0, TAU, 37)]
        q.tube(ring, .020, "reifen", 8, False)
        q.tube([(c[0] + (R - .045) * math.cos(t), 0, c[2] + (R - .045) * math.sin(t)) for t in np.linspace(0, TAU, 37)], .011, "zug_chrom", 6, False)
        for k in range(18):
            a = TAU * k / 18
            q.tube([c + (0, .025 * (1 if k % 2 else -1), 0), c + ((R - .05) * math.cos(a + .25 * (-1) ** (k // 2)), 0, (R - .05) * math.sin(a + .25 * (-1) ** (k // 2)))], .0014, "zug_chrom", 4, False)
        zylinder(q, c - (0, .05, 0), c + (0, .05, 0), .020, "zug_chrom", 12)
        q.tube([(c[0] + (R + .03) * math.cos(t), 0, c[2] + (R + .03) * math.sin(t)) for t in np.linspace(.35, 2.9 if c is hr else 2.3, 18)], [.018] * 18, lack, 6)
    for a, c, r in ((tl, st, .016), (tl, lk - (0, 0, .10), .018), (st - (-.02, 0, .06), lk, .016), (tl, hr, .011), (st, hr, .009)):
        if c is hr:
            for e in (-.05, .05):
                q.tube([a + (0, e * .4, 0), c + (0, e, 0)], r, lack, 8)
        else:
            q.tube([a, c], r, lack, 10)
    q.tube([lk + (-.03, 0, .06), lk - (-.03, 0, .12), vr + (-.05, 0, .30)], .017, lack, 10)
    for e in (-.05, .05):
        q.tube([vr + (-.05, e * .6, .32), vr + (-.02, e, .15), vr + (0, e, 0)], .010, lack, 8)
    q.tube([st, st + (-.03, 0, .12)], .012, "zug_chrom", 10)
    q.loft([[(st[0] + x, .085 * w * math.cos(a), st[2] + .15 + .028 * math.sin(a) * h) for a in np.linspace(0, TAU, 15)[:-1]] for x, w, h in ((-.16, .55, .6), (-.13, 1, 1), (-.05, .85, 1), (.03, .35, .9), (.10, .28, .8), (.12, .15, .4))], "polster_leder")
    q.tube([lk + (-.03, 0, .06), lk + (-.04, 0, .13)], .012, "zug_chrom", 10)
    q.tube([lk + (-.22, -.27, .15), lk + (-.10, -.24, .16), lk + (-.03, -.10, .13), lk + (-.03, .10, .13), lk + (-.10, .24, .16), lk + (-.22, .27, .15)], .011, "zug_chrom", 8)
    for e in (-1, 1):
        q.tube([lk + (-.24, e * .273, .149), lk + (-.13, e * .25, .158)], .016, "polster_leder", 8)
    q.revolve([(.010, -.03), (.085, -.028), (.085, -.024), (.010, -.022)], "zug_chrom", 24, "y", tuple(tl))
    for s in (-1, 1):
        p = tl + (s * .12, s * .07, -s * .12)
        q.tube([tl + (0, s * .03, 0), tl + (s * .12, s * .045, -s * .12)], .009, "zug_chrom", 8)
        q.rbox(tuple(p + (0, s * .03, 0)), (.09, .09, .022), "gummi", .006, 1)
    q.rbox(tuple((tl + hr) / 2 + (0, -.045, .02)), (.42, .012, .07), lack, .005, 1)
    q.tube([hr + (-.16, -.05, .40), hr + (.16, -.05, .40)], .006, "zug_schwarz", 6), q.tube([hr + (-.16, .05, .40), hr + (.16, .05, .40)], .006, "zug_schwarz", 6)
    for x in (-.16, 0, .16):
        q.tube([hr + (x, -.05, .40), hr + (x, .05, .40)], .005, "zug_schwarz", 6)
    for e in (-.05, .05):
        q.tube([hr + (0, e, 0), hr + (-.05, e, .40)], .005, "zug_schwarz", 6)
    q.revolve([(.0005, -.03), (.035, -.02), (.038, .03), (.0005, .035)], "zug_chrom", 16, "x", tuple(lk + (.06, 0, .02)))
    q.tube([tl + (-.05, .05, -.02), (-.22, .20, .01)], .007, "zug_schwarz", 6)
    return q


def radstaender(H, x, y, z, n=6, rz=0, voll=(0, 2, 3, 5)):
    """Anlehnbügel mit einigen Rädern."""
    def buegel():
        q = Netz().tube([(-.38, 0, 0), (-.38, 0, .72), (-.33, 0, .80), (.33, 0, .80), (.38, 0, .72), (.38, 0, 0)], .022, "bahn_stahl", 12)
        for e in (-.38, .38):
            q.rbox((e, 0, .006), (.14, .14, .012), "bahn_stahl", .003, 1)
        return q
    for i in range(n):
        T = at(x, y, z, rz) @ at(0, i * .78, 0)
        H.viel("radbuegel", buegel, T)
        wand_T(H, T, -.4, -.03, 0, .4, .03, .82)
        if i in voll:
            f = ("halt_akzent", "lack_schwarz", "lack_creme")[i % 3]
            H.viel("fahrrad_" + f, lambda f=f: fahrrad(f), T @ at(.02, .16, 0, .03 * (-1) ** i) @ at(0, 0, 0, 0, .05))
            wand_T(H, T, -.8, .05, 0, .85, .28, 1.0)


def stele(H, x, y, z, rz, titel="FAHRPLAN"):
    """Informationssäule mit Netzplan und Uhr."""
    T = at(x, y, z, rz)
    b = H.z("schilder")
    q = Netz().rbox((0, 0, 1.15), (1.16, .20, 2.30), "halt_akzent", .03, 3)
    q.rbox((0, 0, .05), (1.24, .28, .10), "bahn_stahl", .01, 1)
    b.add(q, T)
    for k, r in enumerate((0, math.pi)):
        M = T @ at(0, 0, 0, r)
        text(b, titel, "BebasNeue", .17, "schrift_weiss", M @ at(0, -.103, 2.04), 0)
        p = (M @ np.array([0, -.106, 1.34, 1]))[:3]
        H.schirm(f"linie_{k}", *p, 1.0, 1.12, rz + r, 0, False)
    wand_T(H, T, -.6, -.14, 0, .6, .14, 2.3)


def pavillon(H, aussen, sockel, innen, boden_mat, decke="decke_bretter", rahmen="lack_anthrazit", x0=-21.0, x1=-8.0, w=2.7, fensterh=2.1, plakate=("nizza", "alpen", "paris", "provence")):
    """Ladenpavillon unter dem Bahnsteig, begehbar: Schaufenster an den Längsseiten, Automatiktür nach Osten."""
    z0, z1, t = STR, STR + 3.25, .22
    L = x1 - x0
    fen = lambda: [loch(1.9 + k * 3.07, 2.55, z0 + .55, fensterh, laibung=rahmen) for k in range(4)]
    b = H.z("bau_pavillon")
    for p0, p1 in (((x0, -w), (x1, -w)), ((x1, w), (x0, w))):
        lo = fen() if p0[1] < 0 else []                                  # Nordseite: innen Regale, außen Schaukästen
        T = mauer(H, "bau_pavillon", p0, p1, z0, z1, t, aussen, innen, lo)
        for q in lo:
            fenster(H, T, q["c"], q["w"], q["u"], q["h"], 0, .10, rahmen, (3, 1))
        d = np.array(p1) - p0
        d = d / np.linalg.norm(d)
        gesims(b, p0, p1, z0, [(.05, 0), (.05, .42), (.02, .46)], sockel)
    for k, d in enumerate(plakate):
        plakat(H, x1 - 2.0 - k * 2.9, w + .005, z0 + 1.55, math.pi, d, 1.15, 1.65)
    mauer(H, "bau_pavillon", (x0, w), (x0, -w), z0, z1, t, aussen, innen, [])
    mauer(H, "bau_pavillon", (x1, -w), (x1, w), z0, z1, t, aussen, innen, [loch(w, 2.4, z0, 2.75, offen=True, laibung=rahmen)])
    schiebetuer(H, 0, x1 - .11, 0, z0, HALF, 2.36, 2.74)
    b.flat([(x0 + t, -w + t, z0 + .004), (x1, -w + t, z0 + .004), (x1, w - t, z0 + .004), (x0 + t, w - t, z0 + .004)], boden_mat, n=(0, 0, 1))
    b.flat([(x0 + t, -w + t, z0 + 3.0), (x1 - t, -w + t, z0 + 3.0), (x1 - t, w - t, z0 + 3.0), (x0 + t, w - t, z0 + 3.0)], decke, n=(0, 0, -1))
    b.rbox(((x0 + x1) / 2, 0, z1 + .06), (L + .9, 2 * w + .7, .16), rahmen, .02, 2)      # flaches Dach mit Überstand
    b.rbox(((x0 + x1) / 2, 0, z1 + .17), (L + .7, 2 * w + .5, .06), "bitumen", .01, 1)
    H.wand(x0, -w, z1 - .1, x1, w, z1 + .2)
    l = H.z("pavillon_licht")
    for y in (-1.3, 1.3):
        l.rbox(((x0 + x1) / 2, y, z0 + 2.985), (L - 1.4, .06, .03), "leucht_linie", .004, 1)
    for k in range(4):
        H.lampe(x0 + 1.7 + k * 3.2, 0, z0 + 2.8, .62, 6.5, art="rund")
    merke(H, "raeume", p=(x0 + t, -w + t, z0), q=(x1 - t, w - t, z0 + 3.0))


# ---- Dächer ----------------------------------------------------------------------------------------------------------------------
XD = 25.0


def strand_z(y):
    return 3.22 + 1.05 * (abs(y) / 4.7) ** 1.7


def dach_strand(H):
    """Schmetterlingsdach: Leimholzrippen auf weißen Astsäulen, Lattenuntersicht, weiße Dachhaut, farbiger Rand."""
    b, w = H.z("bau_dach"), 4.7
    ys = np.linspace(-w, w, 25)
    def rippe():
        o = [(y, strand_z(y)) for y in ys]
        u = [(y, strand_z(y) - .34 + .20 * (abs(y) / w) ** 1.5) for y in ys]
        return wange(Netz(), u + o[::-1], -.07, .07, "halt_leimholz", .008, (), 40)
    for k in range(21):
        H.viel("bau_rippe", rippe, at(-XD + k * 2.5, 0, 0))
    for y in np.arange(-w + .12, w - .05, .165):                         # Latten längs
        g = math.atan((strand_z(y + .01) - strand_z(y - .01)) / .02)
        b.add(Netz().rbox((0, 0, 0), (2 * XD + .5, .105, .026), "halt_latten", .004, 1), at(0, y, strand_z(y) + .016, 0, g))
    for off, up in ((.045, False), (.13, True)):
        G = np.array([[(x, y, strand_z(y) + off) for y in np.linspace(-w - .12, w + .12, 33)] for x in (-XD - .35, XD + .35)])
        t = Netz().grid(G, "x")
        b.grid(G, "halt_membran" if up else "zug_dunkel", flip=bool((np.concatenate(t.N)[0][2] > 0) != up))
    for s in (-1, 1):
        b.rbox((0, s * (w + .14), strand_z(w) + .05), (2 * XD + .8, .09, .24), "halt_akzent", .03, 3)
        b.tube([(-XD - .4, s * (w + .20), strand_z(w) - .10), (XD + .4, s * (w + .20), strand_z(w) - .10)], .03, "halt_weiss", 10)
        rand = [(y, strand_z(y) + .15) for y in ys] + [(y, strand_z(y) - .05) for y in ys[::-1]]
        wange(b, rand, s * (XD + .35) - .04, s * (XD + .35) + .04, "halt_akzent", .01, (), 40)
        b.rbox((0, s * 1.9, strand_z(1.9) - .012), (2 * XD - 1.0, .05, .03), "leucht_linie", .004, 1)
    b.rbox((0, 0, strand_z(0) + .15), (2 * XD + .5, .5, .06), "zink", .02, 1)
    def saeule():
        q = Netz()
        q.revolve([(.0005, .06), (.24, .06), (.24, 0)][::-1], "halt_weiss", 24, "z")
        q.tube([(0, 0, .02), (0, 0, 1.0), (0, 0, 1.75)], [.115, .105, .10], "halt_weiss", 20)
        for ex in (-1, 1):
            for ey in (-1, 1):
                P = [(ex * 1.95 * u ** 1.25, ey * 2.35 * u ** 1.1, 1.62 + (strand_z(2.35) - .20 - 1.62) * u) for u in np.linspace(0, 1, 9)]
                q.tube(P, [.082 - .036 * u for u in np.linspace(0, 1, 9)], "halt_weiss", 14)
                q.rbox((P[-1][0], P[-1][1], P[-1][2] + .05), (.14, .22, .16), "halt_weiss", .02, 2)
        q.revolve([(.10, 1.62), (.135, 1.68), (.13, 1.78), (.06, 1.86), (.0005, 1.88)], "halt_weiss", 20, "z")
        for e in (-1, 1):                                                # Längsholm unter den Rippen
            balken(q, (-2.6, e * 2.35, strand_z(2.35) - .24 + .06), (2.6, e * 2.35, strand_z(2.35) - .24 + .06), .10, .14, "halt_leimholz")
        return q
    for x in SAEULEN:
        H.viel("bau_dachsaeule", saeule, at(x, 0, 0))
        H.wand(x - .12, -.12, 0, x + .12, .12, 2.4)
    for k in range(8):
        for s in (-1, 1):
            H.lampe(-21.5 + k * 6.1, s * 1.9, 3.3, .8, 6.5)
    return lambda y: strand_z(y) - .05


def dach_stadt(H):
    """Stahl-Glas-Dach: Gabelstützen mit Kragarmen, Milchglasfelder, Blechstreifen in der Mitte."""
    b, g, w = H.z("bau_dach"), H.z("bau_dach_glas"), 4.6
    zz = lambda y: 3.32 + .30 * abs(y) / w
    def stuetze():
        q = Netz()
        q.rbox((0, 0, .02), (.42, .42, .04), "bahn_stahl", .006, 1)
        for e in (-1, 1):
            balken(q, (0, e * .13, .03), (0, e * .13, 3.12), .16, .09, "bahn_gruen", (0, 1, 0), "U", .014)
            wange(q, [(e * .06, 2.72), (e * .06, zz(0) - .02), (e * w, zz(w) - .02), (e * w, zz(w) - .12)], -.05, .05, "bahn_gruen", .006)
            for k in range(3):
                q.rbox((0, e * (.55 + k * .6), 3.12 - k * .0 + .03 * k), (.13, .02, .02), "bahn_gruen", .004, 1)
        for z in (.7, 1.5, 2.3):
            q.rbox((0, 0, z), (.05, .20, .08), "bahn_gruen", .006, 1)
        bolts(q, [(a * .15, c * .15, .04) for a in (-1, 1) for c in (-1, 1)], (0, 0, 1), .022, "bahn_gruen")
        return q
    xs = [-23.5, -20.9 + .0, -12.5, -4.0, 3.5, 10.3, 21.0, 23.6]
    for x in SAEULEN:
        H.viel("bau_dachsaeule", stuetze, at(x, 0, 0))
        H.wand(x - .14, -.2, 0, x + .14, .2, 2.7)
    for s in (-1, 1):
        for y, h in ((.35, .18), (1.75, .14), (3.2, .14), (4.5, .20)):
            balken(b, (-XD, s * y, zz(y) + .06), (XD, s * y, zz(y) + .06), .08, h, "bahn_gruen", form="I", t=.012)
        b.rbox((0, s * (w + .10), zz(w) + .08), (2 * XD + .3, .05, .30), "halt_akzent", .012, 2)
        for k in range(26):
            x = -XD + k * 2.0
            balken(b, (x, s * .4, zz(.4) + .15), (x, s * w, zz(w) + .15), .05, .05, "bahn_gruen")
            if k < 25:
                g.flat([(x + .03, s * 1.0, zz(1.0) + .18), (x + 1.97, s * 1.0, zz(1.0) + .18), (x + 1.97, s * w, zz(w) + .18), (x + .03, s * w, zz(w) + .18)], "glas_dach", n=(0, 0, 1))
        b.rbox((0, s * 2.45, zz(2.45) - .02), (2 * XD - 1, .07, .05), "leucht_linie", .006, 1)
    b.rbox((0, 0, zz(0) + .22), (2 * XD + .2, 2.1, .05), "zink", .01, 1)
    b.rbox((0, 0, zz(0) + .06), (2 * XD, .62, .03), "halt_latten", .006, 1)
    for k in range(8):
        for s in (-1, 1):
            H.lampe(-21.5 + k * 6.1, s * 2.4, 3.3, .8, 6.5)
    return lambda y: zz(y) + .02


def dach_flug(H):
    """Weißer Flügel mit weichen Kanten und runden Oberlichtern auf Trichtersäulen."""
    b, g, w = H.z("bau_dach"), H.z("bau_dach_glas"), 4.8
    ob = [-18.2, -8.2, 7.0, 16.0]                                        # Oberlichter
    y_ = lambda t: w * np.sin(t)
    unten = lambda u, v: np.stack([u, v, 3.18 + .42 * (np.abs(v) / w) ** 2.2], 1)
    oben = lambda u, v: np.stack([u, v, 4.02 - .42 * (np.abs(v) / w) ** 2.2], 1)
    X = XD + .5
    ks = [[(x + 1.25 * math.cos(a), 1.25 * math.sin(a)) for a in np.linspace(0, TAU, 33)[:-1]] for x in ob]
    us, vs = np.linspace(-X, X, 61), np.linspace(-w, w, 25)
    b.skin(unten, us, vs, "halt_weiss_glatt", holes=ks, flip=True)
    b.skin(oben, us, vs, "halt_weiss_glatt", holes=ks)
    for k in ks:
        P = np.array(k)
        a, c = unten(P[:, 0], P[:, 1]), oben(P[:, 0], P[:, 1])
        G = np.stack([a, c])
        t = Netz().grid(G, "x", cv=True)
        m = P.mean(0)
        inn = (np.concatenate(t.N)[0][:2] @ (m - P[0])) > 0
        b.grid(G, "halt_weiss_glatt", cv=True, flip=not inn)
        g.flat([(*p[:2], p[2] + .03) for p in c], "glas_dach", n=(0, 0, 1))
        b.tube([tuple(p + (0, 0, .02)) for p in np.concatenate([c, c[:1]])], .035, "flug_metall", 8, False)
    for s in (-1, 1):                                                    # runde Kanten
        b.tube([(-X, s * w, 3.60), (X, s * w, 3.60)], .06, "halt_akzent", 14)
        o = [(y, 4.02 - .42 * (abs(y) / w) ** 2.2) for y in vs] + [(y, 3.18 + .42 * (abs(y) / w) ** 2.2) for y in vs[::-1]]
        wange(b, o, s * X - .03, s * X + .03, "halt_weiss_glatt", .01, (), 40)
        for y in (2.75,):
            b.rbox((0, s * y, 3.18 + .42 * (y / w) ** 2.2 - .004), (2 * X - 2, .05, .02), "leucht_linie", .004, 1)
    def saeule():
        q = Netz()
        q.revolve([(.30, 0), (.30, .04), None, (.21, .04), (.17, .5), (.16, 1.5), (.20, 2.2), (.36, 2.75), (.72, 3.10), (1.15, 3.21)], "halt_weiss_glatt", 40, "z")
        q.revolve([(.315, 0), (.315, .06), (.25, .08)], "flug_metall", 32, "z")
        return q
    for x in SAEULEN:
        H.viel("bau_dachsaeule", saeule, at(x, 0, 0))
        H.wand(x - .18, -.18, 0, x + .18, .18, 2.6)
    for k in range(8):
        for s in (-1, 1):
            H.lampe(-21.5 + k * 6.1, s * 2.75, 3.15, .8, 6.5)
    return lambda y: 3.18 + .42 * (abs(y) / w) ** 2.2


# ---- Waren für Strand und Winter ----------------------------------------------------------------------------------------------------
def surfbrett(a="halt_akzent", c="halt_membran", L=2.1):
    """Surfbrett, aufrecht, Unterseite nach -y, Heck bei z = 0."""
    q = Netz()
    n, m = 25, 20
    R = []
    for u in np.linspace(0, 1, n):
        z = L * u
        w = .27 * math.sin(math.pi * min(1, .10 + .90 * u) ** .72) ** .62 + .004
        y = .10 * max(0, u - .55) ** 2 * 5 * .45 + .02 * max(0, .25 - u)
        t = .034 * math.sin(math.pi * min(.985, .06 + .93 * u)) ** .5
        R.append([(w * math.cos(s), y + t * math.copysign(abs(math.sin(s)) ** .8, math.sin(s)), z) for s in np.linspace(0, TAU, m + 1)[:-1]])
    q.loft(R, c)
    S = lambda u, v: np.stack([v, np.interp(u, np.linspace(0, 1, n), [r[15][1] for r in R]) - .0025, u * L], 1)
    for e in (-.055, .055):
        q.skin(S, np.linspace(.10, .92, 14), [e - .028, e + .028], a, flip=False)
        q.skin(S, np.linspace(.10, .92, 14), [e - .028, e + .028], a, flip=True)
    for e in (-.09, 0, .09):
        extrude(q, [(-.05, 0), (.05, 0), (.075, .09), (.05, .11)], -.004, .004, "flug_dunkel", at(e, -.03, .16, HALF) @ at(0, 0, 0, 0, 0) @ at(rx=HALF), .001)
    return q


def eimer(m="dose_gelb"):
    q = Netz().revolve([(.0005, 0), (.060, 0), None, (.060, 0), (.085, .15), (.092, .15), (.092, .162), (.080, .162), (.057, .012), (.0005, .012)], m, 24, "z")
    q.tube([(.086 * math.cos(t), .02, .155 + .10 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .004, "halt_membran", 6)
    q.tube([(.02, 0, .03), (.05, .01, .27)], .008, "dose_rot", 8)
    q.rbox((.055, .012, .30), (.055, .012, .085), "dose_rot", .005, 2)
    return q


def ball(m=("dose_rot", "halt_membran", "dose_blau"), r=.14):
    q = Netz()
    for k in range(6):
        t = np.linspace(k * TAU / 6, (k + 1) * TAU / 6, 6)
        p = np.linspace(.02, math.pi - .02, 13)
        G = np.array([[(r * math.sin(a) * math.cos(s), r * math.sin(a) * math.sin(s), r + r * math.cos(a)) for s in t] for a in p])
        x = Netz().grid(G, "x")
        q.grid(G, m[k % 3], flip=bool(np.concatenate(x.N)[40] @ (G.reshape(-1, 3)[40] - (0, 0, r)) < 0))
    return q


def schwimmring(m="dose_rot", R=.30, r=.085):
    """Schwimmreifen, hängend in der xz-Ebene, Mitte im Ursprung."""
    q = Netz()
    for k in range(8):
        t = np.linspace(k * TAU / 8, (k + 1) * TAU / 8, 6)
        s = np.linspace(0, TAU, 17)
        G = np.array([[((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a)) for b in s] for a in t])
        x = Netz().grid(G, "x")
        c = np.array([R * math.cos(t[2]), 0, R * math.sin(t[2])])
        q.grid(G, m if k % 2 else "halt_membran", flip=bool(np.concatenate(x.N)[2 * 17] @ (G[2, 0] - c) < 0))
    return q


def handtuch(m):
    """Gerolltes Badetuch, Achse entlang x."""
    q = Netz()
    s = [(.004 * k ** .5 * 1.0 + .0048 * k * .35) for k in range(40)]
    P = [(-.0 + s[k] * math.cos(k * .55), .075 + s[k] * math.sin(k * .55)) for k in range(40)]
    r = max(s) + .004
    zylinder(q, (-.20, 0, r), (.20, 0, r), r, m, 28, .012)
    for e in (-1, 1):
        q.tube([(e * .2015, p[0], p[1] - .075 + r) for p in P], .0022, "halt_membran", 4, False)
    q.rbox((0, 0, r), (.05, 2 * r + .004, 2 * r + .004), "karton", r * .98, 6)
    return q


def liegestuhl(stoff="markise_blau"):
    """Holzliegestuhl mit Stoffbahn, Blick nach -y."""
    q = Netz()
    m = "halt_leimholz"
    for e in (-1, 1):
        balken(q, (e * .27, -.62, .02), (e * .27, .48, 1.02), .03, .05, m)
        balken(q, (e * .235, .52, .02), (e * .235, -.42, .46), .03, .05, m)
        balken(q, (e * .20, .05, .03), (e * .20, .30, .80), .025, .035, m)
    for y, z in ((-.60, .035), (.47, 1.01), (-.41, .455), (.51, .035), (.06, .035)):
        q.tube([(-.29, y, z), (.29, y, z)], .014, m, 10)
    P = [(-.42, .47), (-.30, .33), (-.12, .29), (.05, .36), (.20, .55), (.34, .80), (.46, 1.02)]
    for o, up in ((0, 1), (-.006, -1)):
        G = np.array([[(x, y, z + o) for y, z in P] for x in (-.21, .21)])
        t = Netz().grid(G, "x")
        q.grid(G, stoff, flip=bool((np.concatenate(t.N)[2][2] > 0) != (up > 0)))
    return q


def ski(m="dose_rot", stock=True):
    """Ein Paar Ski, aufrecht, mit Bindung und Stöcken; Blick nach -y."""
    q = Netz()
    for e in (-1, 1):
        P = [(u * 1.68, .0 + .012 * math.sin(u * math.pi) + (.10 * max(0, u - .90) ** 1.5 * 25 * .4 if u > .9 else 0)) for u in np.linspace(0, 1, 22)]
        R = []
        for (z, y), u in zip(P, np.linspace(0, 1, 22)):
            w = (.056 - .018 * math.sin(math.pi * min(1, u / .95))) * (1 if u < .93 else max(.25, 1 - ((u - .93) / .07) ** 2 * .8))
            R.append([(e * .062 + a * w, y + b * .006, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        q.loft(R, m)
        q.rbox((e * .062, -.022, .66), (.055, .035, .11), "flug_dunkel", .008, 2), q.rbox((e * .062, -.028, .95), (.06, .045, .09), "flug_dunkel", .01, 2)
        q.rbox((e * .062, -.016, .80), (.035, .012, .24), "flug_metall", .003, 1)
        if stock:
            q.tube([(e * .15, -.03, .02), (e * .13, -.03, 1.18)], .007, m, 8)
            q.tube([(e * .13, -.03, 1.08), (e * .1285, -.03, 1.22)], .015, "gummi", 10)
            q.revolve([(.0005, 0), (.040, 0), (.040, .006), (.0005, .012)], "flug_dunkel", 14, "z", (e * .1485, -.03, .08))
    return q


def snowboard(m="halt_akzent"):
    q = Netz()
    R = []
    for u in np.linspace(0, 1, 23):
        z = 1.52 * u
        w = (.145 - .025 * math.sin(math.pi * u)) * min(1, math.sqrt(max(1e-4, 1 - max(0, abs(u - .5) * 2 - .80) ** 2 / .0405)))
        y = 1.2 * max(0, abs(u - .5) - .40) ** 1.6
        R.append([(a * w, y + b * .006, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    q.loft(R, m)
    for z in (.50, 1.02):
        q.rbox((0, -.022, z), (.24, .03, .13), "flug_dunkel", .012, 2), q.rbox((.10, -.10, z), (.03, .14, .12), "flug_dunkel", .012, 2)
        q.rbox((-.02, -.055, z), (.17, .035, .035), "flug_grau", .008, 1)
    return q


def schlitten():
    q = Netz()
    for e in (-1, 1):
        P = [(-.50, 0, .02), (.36, 0, .02), (.50, 0, .06), (.57, 0, .16), (.54, 0, .26), (.44, 0, .29), (-.48, 0, .29)]
        q.tube([(x, e * .17, z) for x, _, z in P], .014, "halt_leimholz", 8)
        q.tube([(x, e * .17, z - .012) for x, _, z in P[:4]], .008, "flug_metall", 6)
        for x in (-.32, .05, .34):
            q.tube([(x, e * .17, .03), (x, e * .14, .28)], .013, "halt_leimholz", 8)
    for k in range(5):
        q.rbox((-.02, -.13 + k * .065, .305), (1.0, .045, .016), "halt_leimholz", .004, 1)
    q.tube([(.52, -.17, .24), (.72, -.05, .10), (.78, 0, .04), (.72, .05, .10), (.52, .17, .24)], .004, "seil", 6, False)
    return q
