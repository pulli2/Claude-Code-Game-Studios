"""Ganze Räume und größere Einbauten, die in mehreren Wachen vorkommen: Treppenhaus, WC, Theke, Bildschirmwand, Stahlregale."""
from blaukern import *  # noqa: F401,F403


def treppenhaus(H, x0, y0, x1, y1, h, wand="wand_wache_blau", ziel="1. Obergeschoss"):
    """Zweiläufige Treppe mit Wendepodest an y1. Zugang bei y0, oben endet sie vor einer verschlossenen Tür in der Wand y0."""
    b = H.z("treppe")
    bw = (x1 - x0 - .16) / 2
    n = 2 * round(h / 2 / .172)
    s, tr, pod = h / n, .272, 1.35
    lauf = (n // 2 - 1) * tr
    ya, yb = y1 - pod - lauf, y1 - pod
    mitte = (x0 + x1) / 2
    def stufen(cx, ys, zs, sg):
        """Lauf mit n/2 Steigungen; sg +1 steigt nach +y."""
        P = []
        for k in range(n // 2):
            z = zs + (k + 1) * s
            y = ys + sg * k * tr
            if k < n // 2 - 1:
                b.rbox((cx, y + sg * tr / 2, z - .02), (bw - .02, tr + .03, .04), "granit_hell", .008, 1)
                b.rbox((cx, y + sg * .03, z + .001), (bw - .10, .035, .004), "gestell_schwarz", .001, 1)
            b.rbox((cx, y + sg * .008, z - s / 2 - .02), (bw - .02, .016, s - .02), "sichtbeton_hell", .001, 1)
        ye = ys + sg * lauf
        d = .26
        q = [(ys, zs), (ys + sg * .001, zs + s * .8), (ye, zs + s * (n // 2 - .2)), (ye, zs + s * (n // 2) - d - .1), (ys + sg * d * 1.4, zs)]
        for e in (-1, 1):
            wange(b, q, cx + e * (bw / 2 - .012), cx + e * (bw / 2 + .012), "sichtbeton_hell", .002)
        b.flat([(cx - bw / 2, q[4][0], zs), (cx + bw / 2, q[4][0], zs), (cx + bw / 2, ye, q[3][1]), (cx - bw / 2, ye, q[3][1])], "sichtbeton_hell", n=(0, 0, -1))
        merke(H, "rampen", p=(cx, ys - sg * .12, zs), q=(cx, ye + sg * .02, zs + s * (n // 2)), b=bw)
        return (ys, zs, ye, zs + s * (n // 2))
    L1 = stufen(x0 + bw / 2, ya, 0, 1)
    b.rbox((mitte, y1 - pod / 2, h / 2 - .09), (x1 - x0, pod, .18), "sichtbeton_hell", .004, 1)
    b.flat([(x0, y1 - pod, h / 2 + .002), (x1, y1 - pod, h / 2 + .002), (x1, y1, h / 2 + .002), (x0, y1, h / 2 + .002)], "granit_hell", n=(0, 0, 1))
    H.wand(x0, y1 - pod, h / 2 - .18, x1, y1, h / 2)
    L2 = stufen(x1 - bw / 2, yb, h / 2, -1)
    b.rbox((mitte, (y0 + ya) / 2, h - .09), (x1 - x0, ya - y0, .18), "sichtbeton_hell", .004, 1)
    b.flat([(x0, y0, h + .002), (x1, y0, h + .002), (x1, ya, h + .002), (x0, ya, h + .002)], "granit_hell", n=(0, 0, 1))
    H.wand(x0, y0, h - .18, x1, ya, h)
    for x, l, w in ((x0 + bw + .03, L1, 1), (x1 - bw - .03, L2, -1)):            # Geländer am Auge
        y_, z_, ye, ze = l
        P = [(x, y_ + (ye - y_) * t, z_ + s * .5 + (ze - z_ - s * .5) * t + .95) for t in (0, 1)]
        b.tube([(x, P[0][1] - w * .25, P[0][2] - .02), *P, (x, P[1][1] + w * .12, P[1][2] + .01)], .021, "stahl_gebuerstet", 12)
        for k in range(n // 2):
            t = (k + .5) / (n // 2)
            yy = y_ + (ye - y_) * t
            b.tube([(x, yy, z_ + (ze - z_) * t - .06), (x, yy, z_ + s * .5 + (ze - z_ - s * .5) * t + .95)], .008, "stahl_gebuerstet", 6, False)
        merke(H, "schraegen", p=(x, y_, z_), q=(x, ye, ze), b=.06, h=1.05)
    for z, y in ((h, ya),):                                      # Brüstung oben über dem unteren Lauf
        b.tube([(x0, y + .05, z + 1.0), (x0 + bw + .05, y + .05, z + 1.0)], .021, "stahl_gebuerstet", 12)
        for k in range(12):
            xx = x0 + .06 + k * bw / 11.5
            b.tube([(xx, y + .05, z), (xx, y + .05, z + 1.0)], .008, "stahl_gebuerstet", 6, False)
        H.wand(x0, y + .02, z, x0 + bw, y + .08, z + 1.05)
    return ya


def wc_raum(H, name, x0, y0, x1, y1, h, tuer, kabinen=2, boden="fliesen_bad", spiegel_w=1.5):
    """WC mit Kabinen an y1 und Waschtisch an der Wand x0. tuer: (seite, von, bis)."""
    zimmerflaeche(H, x0, y0, x1, y1, h, boden, sockel=None, licht=[((x0 + x1) / 2, y0 + (y1 - y0) * f) for f in (.25, .72)], e=1.0, r=5.0)
    b = H.z("wc_" + name)
    kw = min(1.05, (x1 - x0) / kabinen)
    yk = y1 - 1.55
    for i in range(kabinen):
        a, c = x1 - (i + 1) * kw, x1 - i * kw
        if a > x0 + .1:
            b.rbox((a, (yk + y1) / 2, 1.08), (.028, y1 - yk, 1.95), "trennwand", .005)
            H.wand(a - .02, yk, 0, a + .02, y1, 2.05)
        for e in (-1, 1):
            b.rbox(((a + c) / 2 + e * (kw / 2 + .37) / 2, yk, 1.08), (kw / 2 - .37, .028, 1.95), "trennwand", .005)
        q = Netz().rbox((.37, 0, 1.06), (.735, .026, 1.88), "trennwand", .005)
        for sd in (-1, 1):
            q.rbox((.67, sd * .025, 1.0), (.03, .035, .12), "stahl_gebuerstet", .008)
        H.teil(f"wctuer_{name}_{i}", q, at((a + c) / 2 - .37, yk, 0), art="dreh", grad=80, text="Kabinentür")
        b.add(wc_becken(), at((a + c) / 2, y1 - .01, 0))
        H.wand((a + c) / 2 - .2, y1 - .56, 0, (a + c) / 2 + .2, y1, .42)
    ym = y0 + .35 + spiegel_w / 2
    waschtisch(H, name, at(x0, ym, 0, HALF), spiegel_w)


def wc_becken():
    t = Netz()
    RR = lambda a, c, zz, yy: [(a * math.cos(TAU * k / 28), -yy + c * math.sin(TAU * k / 28), zz) for k in range(28)]
    t.loft([RR(.12, .16, .12, .24), RR(.16, .22, .25, .28), RR(.185, .27, .38, .30), RR(.19, .275, .41, .30), RR(.14, .20, .41, .31), RR(.11, .16, .30, .31), RR(.05, .07, .22, .30)], "porzellan", True, True)
    t.rbox((0, -.01, .95), (.26, .02, .17), "stahl_gebuerstet", .006)
    t.rbox((-.06, -.024, .95), (.08, .008, .10), "gestell_grau", .003).rbox((.05, -.024, .95), (.10, .008, .10), "gestell_grau", .003)
    t.revolve([(.018, -.05), (.055, -.05), (.055, .05), (.018, .05)], "papier", 18, "x", (.36, -.18, .72))
    t.tube([(.29, -.18, .72), (.43, -.18, .72)], .007, "stahl_gebuerstet", 8)
    t.revolve([(.0005, 0), (.05, 0), (.055, .30), (.0005, .32)], "porzellan", 18, "z", (-.36, -.12, .02))
    return t


def waschtisch(H, name, T, w=1.5, becken=None):
    """Waschtisch an der Wand; Bedienung bei -y, Wand bei y = 0."""
    b = H.z("wc_" + name)
    T = np.asarray(T, float)
    n = becken or max(1, round(w / .8))
    q = Netz()
    q.rbox((0, -.26, .82), (w, .50, .06), "marmor_dunkel", .008)
    q.rbox((0, -.03, .60), (w * .9, .05, .36), "stahl_gebuerstet", .006)
    q.rbox((0, -.012, 1.50), (w, .015, .95), "spiegel", .003)
    q.rbox((0, -.03, 2.02), (w, .05, .035), "kabine_licht", .01)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        R = lambda a, zz: [(x + a * 1.15 * math.cos(TAU * k / 28), -.27 + a * .8 * math.sin(TAU * k / 28), zz) for k in range(28)]
        q.loft([R(.185, .85), R(.20, .866), R(.185, .866), R(.15, .79), R(.05, .755), R(.02, .754)], "porzellan", False, True)
        q.tube([(x, -.07, .85), (x, -.07, 1.0), (x, -.10, 1.03), (x, -.22, 1.01)], .013, "stahl_gebuerstet", 10)
        q.rbox((x, -.07, 1.035), (.03, .05, .016), "stahl_gebuerstet", .005)
        q.rbox((x + .30, -.05, 1.10), (.09, .09, .20), "lack_weiss_matt", .012, 2)
    b.add(q, T)
    wand_T(H, T, -w / 2, -.52, .55, w / 2, 0, .87)


def handtuchspender(H, T):
    H.viel("handtuchspender", lambda: Netz().rbox((0, -.06, 0), (.28, .12, .36), "lack_weiss_matt", .012, 2).rbox((0, -.07, -.185), (.20, .06, .02), "papier", .003, 1).rbox((0, -.122, .02), (.05, .003, .10), "gestell_grau", .001, 1), T)


def monitorwand(H, T, bilder, spalten, w=1.22, h=.69, rand=.018):
    """Bildschirmwand aus nahtlosen Großmonitoren, Mitte unten bei T."""
    b = H.z("monitorwand")
    T = np.asarray(T, float)
    zeilen = math.ceil(len(bilder) / spalten)
    q = Netz().rbox((0, .06, zeilen * h / 2), (spalten * w + .06, .09, zeilen * h + .06), "geraet_schwarz", .01, 1)
    for i, m in enumerate(bilder):
        x, z = -spalten * w / 2 + (i % spalten + .5) * w, (zeilen - 1 - i // spalten + .5) * h
        q.rbox((x, .0, z), (w - .004, .04, h - .004), "geraet_schwarz", .004, 1)
        quad(q, x - w / 2 + rand / 2, z - h / 2 + rand / 2, x + w / 2 - rand / 2, z + h / 2 - rand / 2, -.0212, m)
    b.add(q, T)


def stahlregal(H, T, w=1.2, h=2.0, d=.5, boeden=4, ware=None, seed=1):
    """Lagerregal mit Lochpfosten; ware(q, x, z, r) legt Dinge auf die Böden."""
    T = np.asarray(T, float)
    def netz():
        q = Netz()
        for e in (-1, 1):
            for y in (.02, d - .02):
                q.rbox((e * (w / 2 - .02), y, h / 2), (.04, .04, h), "gestell_grau", .003, 1)
                for k in range(int(h / .1)):
                    q.rbox((e * (w / 2 - .02), y - .0205 if y < .1 else y + .0205, .05 + k * .1), (.010, .002, .03), "gestell_schwarz", .0005, 1)
            q.tube([(e * (w / 2 - .02), .02, .3), (e * (w / 2 - .02), d - .02, h - .3)], .006, "gestell_grau", 6)
        for i in range(boeden):
            z = .12 + i * (h - .16) / (boeden - 1)
            q.rbox((0, d / 2, z), (w, d, .035), "stahl_gebuerstet", .004, 1)
        return q
    H.viel(f"stahlregal_{round(w * 100)}_{round(h * 100)}_{boeden}", netz, T)
    wand_T(H, T, -w / 2, 0, 0, w / 2, d, h)
    if ware:
        for i in range(boeden - (0 if h < 1.9 else 1)):
            ware(H, T @ at(0, d / 2, .138 + i * (h - .16) / (boeden - 1)), w - .1, d, seed * 11 + i)


def ware_kartons(H, T, w, d, seed):
    r = random.Random(seed)
    x = -w / 2
    while True:
        bw = r.choice((.28, .34, .40))
        if x + bw > w / 2:
            break
        if r.random() < .85:
            art = r.randrange(3)
            def netz(bw=bw, art=art):
                hh = (.24, .30, .18)[art]
                q = Netz().rbox((0, 0, hh / 2), (bw - .02, .40, hh), ("karton", "lack_weiss_matt", "karton")[art], .003, 1)
                q.rbox((0, 0, hh - .02), (bw - .012, .408, .04), ("karton", "lack_weiss_matt", "karton")[art], .003, 1)
                q.rbox((0, -.205, hh * .5), (.13, .002, .08), "papier", .0005, 1)
                q.rbox((-.01, -.2065, hh * .5 + .02), (.09, .001, .012), "schrift_dunkel", .0003, 1)
                q.rbox((-.02, -.2065, hh * .5 - .005), (.07, .001, .006), "schrift_dunkel", .0003, 1)
                if art == 0:
                    q.rbox((0, 0, hh + .0005), (.05, .41, .001), "klebeband", .0003, 1)
                return q
            H.viel(f"karton_{round(bw * 100)}_{art}", netz, np.asarray(T) @ at(x + bw / 2, r.uniform(-.01, .02), 0, r.uniform(-.05, .05)))
        x += bw + .01


def drucker(H, T):
    """Großer Bürodrucker auf Unterschrank."""
    def netz():
        q = Netz().rbox((0, -.32, .26), (.60, .60, .48), "geraet_weiss", .012, 2)
        for z in (.16, .32, .45):
            q.rbox((0, -.625, z), (.56, .02, .11), "geraet_grau", .005, 1)
            q.rbox((0, -.637, z + .03), (.16, .012, .02), "geraet_schwarz", .004, 1)
        q.rbox((0, -.32, .72), (.60, .60, .36), "geraet_weiss", .012, 2)
        q.rbox((0, -.50, .75), (.50, .30, .14), "geraet_schwarz", .008, 1)
        q.rbox((0, -.50, .705), (.30, .28, .02), "papier", .002, 1)
        q.rbox((0, -.30, .955), (.60, .54, .10), "geraet_weiss", .015, 2)
        q.add(Netz().rbox((0, 0, 0), (.26, .16, .025), "geraet_schwarz", .006, 1).rbox((0, 0, .0135), (.22, .12, .002), "schirm_sitz", .0005, 1), at(.14, -.60, 1.03, 0, .5))
        q.rbox((-.36, -.30, .62), (.14, .34, .02), "geraet_weiss", .006, 1)
        return q
    H.viel("drucker", netz, T)
    wand_T(H, T, -.32, -.65, 0, .32, 0, 1.0)


def wasserspender(H, T):
    def netz():
        q = Netz().rbox((0, -.17, .50), (.32, .32, .98), "geraet_weiss", .02, 2)
        q.rbox((0, -.33, .80), (.24, .02, .22), "geraet_schwarz", .006, 1)
        q.rbox((0, -.36, .68), (.20, .08, .02), "gestell_grau", .005, 1)
        for e, m in ((-.05, "ordner_blau"), (.05, "taste_rot")):
            q.rbox((e, -.35, .85), (.03, .05, .04), m, .005, 1)
        q.revolve([(.06, .98), (.07, 1.02), (.135, 1.08), (.135, 1.20), (.128, 1.215), (.135, 1.23), (.135, 1.37), (.10, 1.40), (.0005, 1.40)], "wasserflasche", 28, "z", (0, -.17, 0))
        return q
    H.viel("wasserspender", netz, T)
    wand_T(H, T, -.16, -.33, 0, .16, 0, 1.4)


def papierkorb(H, x, y, z=0):
    H.viel("papierkorb", lambda: Netz().revolve([(.0005, .003), (.115, .003), (.145, .30), (.150, .305), (.140, .30), (.110, .012), (.0005, .012)], "geraet_schwarz", 24, "z").rbox((.02, .01, .20), (.12, .10, .08), "papier", .03, 1), at(x, y, z, x * 3))


def trennglas(H, T, w, h=2.6, tuer=None):
    """Glaswand mit schlankem Rahmen; tuer: Mitte der Drehtür (Breite .95)."""
    glasfront(H, T, w, h, max(2, round(w / 1.1)), (), "alu_anthrazit", tuer=tuer)


def stuhlreihe(H, x0, y0, nx, ny, dx=.62, dy=.95, rz=0.0, stoff="sitz_blau"):
    """Einzelstühle für Besprechungen (Schale auf Vierfuß)."""
    for i in range(nx):
        for j in range(ny):
            schalenstuhl(H, at(x0, y0, 0, rz) @ at(i * dx, j * dy, 0, .05 * math.sin(i * 7 + j * 3)), stoff)


def schalenstuhl(H, T, stoff="sitz_blau"):
    def netz():
        q = Netz()
        prof = [(-.22, .435), (-.19, .45), (-.10, .445), (0, .43), (.10, .428), (.165, .45), (.195, .51), (.222, .62), (.247, .74), (.262, .82)]
        G = np.array([[((k / 10 - .5) * (.44 - (.05 if z > .7 else 0)), y - .018 * (2 * k / 10 - 1) ** 4 * (1 if z > .5 else 0), z + .020 * (2 * k / 10 - 1) ** 4 * (1 if z <= .5 else 0)) for k in range(11)] for y, z in prof])
        for f in (0, 1):
            g = G + (np.array([0, .011, -.014]) if f else 0)
            t = np.concatenate(Netz().grid(g, "x").N)[33]
            q.grid(g, stoff, flip=bool((t[2] - t[1] > 0) == bool(f)))
        q.tube([tuple(p + np.array([0, .005, -.007])) for p in list(G[0]) + list(G[1:, -1]) + list(G[-1][::-1][1:]) + list(G[::-1][1:, 0])], .008, stoff, 6, False)
        for e in (-1, 1):
            q.tube([(e * .23, -.22, .008), (e * .19, -.17, .415), (e * .19, .14, .415), (e * .23, .24, .008)], .011, "stahl_gebuerstet", 8)
            for y in (-.22, .24):
                q.revolve([(.0005, 0), (.016, 0), (.014, .02), (.0005, .02)], "gummi", 10, "z", (e * .23, y, 0))
        q.tube([(-.19, -.02, .415), (.19, -.02, .415)], .010, "stahl_gebuerstet", 8)
        return q
    H.viel("schalenstuhl_" + stoff, netz, T)
    sitz(H, T, 0, -.03, .445)
    wand_T(H, T, -.20, -.18, 0, .20, .22, .44)


def besprechungstisch(H, T, w, d, platte="eiche"):
    def netz():
        q = Netz()
        P = rrect(-w / 2, -d / 2, w / 2, d / 2, .08, 5)
        q.loft([[(x * (1 - .004 / w), y * (1 - .004 / d), z) for x, y in P] for z in (.715, .745)], platte)
        for e in (-1, 1):
            q.tube([(e * (w / 2 - .35), -d / 2 + .15, .012), (e * (w / 2 - .35), -d / 2 + .15, .69), (e * (w / 2 - .35), d / 2 - .15, .69), (e * (w / 2 - .35), d / 2 - .15, .012)], .025, "gestell_schwarz", 10)
        q.rbox((0, 0, .69), (w - .7, .06, .04), "gestell_schwarz", .004, 1)
        return q
    H.viel(f"btisch_{round(w * 100)}_{round(d * 100)}_{platte}", netz, T)
    wand_T(H, T, -w / 2, -d / 2, .6, w / 2, d / 2, .75)
