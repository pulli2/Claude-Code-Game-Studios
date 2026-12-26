"""Marktstände, Schirme, Lichterketten, Fahrräder und Blumenkübel für Dorf, Raststätte und Aussichtspunkt: python3 blender/markt.py assets/orte/markt.glb"""
from grund import *


def kugeln(t, mitte, b, d, r, mat, lagen=2):
    """Gehäufte Ware in einer Kiste b x d."""
    M = V(mitte)
    for l in range(lagen):
        nx, ny = max(1, int((b - l * r) / (2.05 * r))), max(1, int((d - l * r) / (2.05 * r)))
        for i in range(nx):
            for k in range(ny):
                p = M + V(((i - (nx - 1) / 2) * 2.05 * r + random.uniform(-.1, .1) * r, (k - (ny - 1) / 2) * 2.05 * r + random.uniform(-.1, .1) * r, r + l * 1.5 * r))
                q = r * random.uniform(.9, 1.06)
                t.drehen([(q * .30, -q * .92), (q * .92, -q * .42), (q, .1 * q), (q * .68, q * .74), (q * .15, q * .86), (0, q * .74)], p, mat, 7)


def kiste(t, mitte, b, d, h, kipp=0.0):
    M = T(*mitte) @ RX(kipp); R = M.to_3x3()
    t.klotz(M @ V((0, 0, .008)), (b, d, .016), "holz_alt", R, .002)
    for s in (-1, 1):
        for z in (.05, h - .03):
            t.klotz(M @ V((0, s * d / 2, z)), (b, .012, .05), "holz_alt", R, .002); t.klotz(M @ V((s * b / 2, 0, z)), (.012, d, .05), "holz_alt", R, .002)
        for u in (-1, 1):
            t.klotz(M @ V((s * (b / 2 - .015), u * (d / 2 - .015), h / 2)), (.025, .025, h), "holz_alt", R, .002)
    return M


def stand(k, farbe):
    """Marktstand 3 x 2,2 m, Verkauf nach vorn, gestreiftes Planendach mit Volant und Lichterkette."""
    random.seed(40 + k)
    t = Bau("stand_%d" % k)
    for x in (-1.45, 1.45):
        for y, h in ((-.95, 2.35), (1.05, 2.75)):
            t.rohr((x, y, 0), (x, y, h), .022, .022, "stahl_zink", 10); t.klotz((x, y, .03), (.22, .22, .06), "beton_glatt", None, .01)
        t.zug([(x, -.95, 2.35), (x, 1.05, 2.75)], .018, "stahl_zink", 8)
    n = 12
    for i in range(n):  # Dachbahnen, Volant mit Bögen
        x0, x1 = -1.6 + i * 3.2 / n, -1.6 + (i + 1) * 3.2 / n
        m = farbe if i % 2 else "plane_weiss"
        for dz, u in ((0, 1), (-.012, -1)):
            r = [[V((x, y, 2.38 + (y + .95) * .2 - .05 * math.sin((y + 1.4) / 2.6 * math.pi) + dz)) for x in (x0, x1)] for y in (-1.4, -.75, -.1, .55, 1.2)]
            t.netz(r if u > 0 else r[::-1], m)
        z = 2.29
        bog = [V((x0 + (x1 - x0) * q / 6, -1.4, z - .20 - .06 * math.sin(math.pi * q / 6))) for q in range(7)]
        f = [V((x0, -1.4, z)), *bog, V((x1, -1.4, z))]
        t.flaeche(f, m); t.flaeche([p + V((0, .012, 0)) for p in f[::-1]], m)
    # Tisch mit Stoffbahn und schräger Auslage
    t.klotz((0, -.55, .74), (2.8, .95, .05), "holz_braun", None, .008)
    v = [V((-1.41 + i * .0705, -1.03 - .018 * math.sin(i * 1.7), 0)) for i in range(41)]
    [t.flaeche([a + V((0, 0, .04)), b + V((0, 0, .04)), b + V((0, 0, .75)), a + V((0, 0, .75))], farbe) for a, b in zip(v[:-1], v[1:])]
    for s in (-1, 1):
        q = [V((s * 1.41, -1.03, .04)), V((s * 1.41, -.08, .04)), V((s * 1.41, -.08, .75)), V((s * 1.41, -1.03, .75))]
        t.flaeche(q if s > 0 else q[::-1], farbe)
    t.klotz((0, .75, .5), (2.4, .5, .04), "holz_braun", None, .006)
    for x in (-1.1, 1.1):
        t.klotz((x, .75, .24), (.05, .45, .48), "holz_braun", None, .006)
    if k == 0:  # Obst und Gemüse
        w = [("tomate", .036), ("saft_orange", .040), ("farbe_gruen", .038), ("kuerbis", .055), ("karotte", .030), ("bluete_gelb", .036), ("apfelrot", .038), ("salatblatt", .06)]
        for i, (m, r) in enumerate(w):
            M = kiste(t, (-1.03 + (i % 4) * .69, -.80 + (i // 4) * .44, .79 + (i // 4) * .10), .62, .40, .13, 14); kugeln(t, M @ V((0, 0, .03)), .56, .35, r, m)
        for i in range(6):
            M = kiste(t, (-1.0 + (i % 3) * .95, .75, .52 + (i // 3) * .19), .62, .40, .17); kugeln(t, M @ V((0, 0, .05)), .56, .35, .045, w[(i * 3) % 8][0], 1)
    elif k == 1:  # Brot und Käse
        for i in range(16):
            x, y = -1.2 + (i % 8) * .19, -.80 + (i // 8) * .30; t.drehen([(0, -.02), (.075, -.015), (.085, .03), (.06, .075), (0, .088)], (x, y, .79), "brotkruste", 14)
        for i in range(9):
            t.zug([(.42 + (i % 3) * .10, -.95, .81 + (i // 3) * .07), (.42 + (i % 3) * .10, -.68, .83 + (i // 3) * .07), (.42 + (i % 3) * .10, -.38, .81 + (i // 3) * .07)], [.022, .038, .020], "brotkruste", 10)
        for i in range(5):
            t.drehen([(0, 0), (.13, 0), (.14, .02), (.14, .07), (.13, .09), (0, .09)], (.92 + (i % 2) * .30, -.75 + (i // 2) * .22, .77 + (.09 if i == 4 else 0)), "kaese", 24)
        t.klotz((-.4, -.25, .80), (.55, .26, .025), "eiche", None, .006)
        for i in range(12):
            t.drehen([(0, 0), (.10, 0), (.115, .05), (.08, .10), (0, .115)], (-1.0 + (i % 6) * .36, .66 + (i // 6) * .2, .52), "brotkruste", 14)
    elif k == 2:  # Blumen
        for i in range(15):
            x, y, z = -1.2 + (i % 5) * .60 + random.uniform(-.04, .04), -.86 + (i // 5) * .30, .77 + (i // 5) * .05
            t.drehen([(.06, 0), (.085, .16), (.08, .16), (0, .14)], (x, y, z), ("terrakotta", "stahl_zink")[i % 2], 14)
            for _ in range(22):
                a, r_ = random.uniform(0, 6.28), random.uniform(0, .11); p = V((x + r_ * math.cos(a), y + r_ * math.sin(a), z + random.uniform(.17, .30))); t.blatt(p, random.uniform(.03, .05), "laub")
            for _ in range(18):
                a, r_ = random.uniform(0, 6.28), random.uniform(0, .13); t.bluete(V((x + r_ * math.cos(a), y + r_ * math.sin(a), z + random.uniform(.27, .38))), random.uniform(.022, .036), ("bluete_rot", "bluete_gelb", "bluete_rosa", "bluete_weiss")[(i * 3 + i // 5) % 4])
        for i in range(5):
            x = -1.1 + i * .55
            t.drehen([(.13, 0), (.15, .34), (.14, .34), (0, .30)], (x, -1.32, 0), "stahl_zink", 18)
            for _ in range(40):
                a, r_ = random.uniform(0, 6.28), random.uniform(0, .17); p = V((x + r_ * math.cos(a), -1.32 + r_ * math.sin(a), random.uniform(.48, .66))); t.zug([(x + r_ * .4 * math.cos(a), -1.32 + r_ * .4 * math.sin(a), .3), p], .003, "maisstiel", 3, False); t.bluete(p, random.uniform(.028, .042), ("bluete_gelb", "bluete_rosa", "bluete_rot", "bluete_weiss", "bluete_gelb")[i], 6)
    else:  # Honig, Marmelade, Kerzen
        for i in range(44):
            x, y, z = -1.28 + (i % 11) * .125, -.90 + (i // 11) * .14, .765 + (i // 11) * .035
            t.drehen([(.034, 0), (.040, .006), (.040, .075), (.030, .088), (0, .088)], (x, y, z), ("bier", "saft_orange", "gluehwein", "bier")[i // 11], 12); t.drehen([(.036, .086), (.036, .104), (0, .104)], (x, y, z), ("gold", "tuch_weiss", "farbe_rot", "gold")[i // 11], 12)
        for i in range(24):
            x, y = .30 + (i % 8) * .13, -.88 + (i // 8) * .22; h = random.uniform(.10, .24); t.drehen([(.028, 0), (.028, h), (.02, h + .004), (0, h - .004)], (x, y, .765), ("wachs", "bluete_gelb", "wachs")[i // 8], 12)
        for i in range(3):
            t.drehen([(.20, 0), (.24, .10), (.23, .20), (.16, .30), (.05, .35), (0, .35)], (-.8 + i * .8, .75, .52), "stroh", 18)
    # Lichterkette unter der Dachkante
    p = [V((-1.5 + i * .25, -1.33, 2.20 - .03 * abs(math.sin(i * math.pi / 4)))) for i in range(13)]; t.zug(p, .005, "kunststoff_schwarz", 4)
    for q in p[1:-1]:
        t.drehen([(0, -.075), (.022, -.05), (.018, -.02), (0, -.01)], q, "leucht_warm", 8)


def schirm(name, farbe):
    """Sonnenschirm 3 m mit Volant."""
    t = Bau(name)
    t.klotz((0, 0, .05), (.6, .6, .10), "beton_glatt", None, .02); t.rohr((0, 0, .1), (0, 0, 2.75), .026, .026, "holz_braun", 12); t.drehen([(.03, 0), (.045, .03), (0, .10)], (0, 0, 2.75), "gold", 12)
    for i in range(8):
        a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4; e = lambda a, r, z: V((r * math.cos(a), r * math.sin(a), z)); m = farbe if i % 2 else "plane_weiss"
        am = (a0 + a1) / 2
        r = [[e(a0, .04, 2.76), e(am, .04, 2.76), e(a1, .04, 2.76)], [e(a0, .8, 2.56), e(am, .75, 2.53), e(a1, .8, 2.56)], [e(a0, 1.55, 2.25), e(am, 1.44, 2.22), e(a1, 1.55, 2.25)], [e(a0, 1.56, 2.07), e(am, 1.45, 2.03), e(a1, 1.56, 2.07)]]
        t.netz(r[::-1], m); t.netz([[p - V((0, 0, .012)) for p in z] for z in r], m)
        t.zug([e(a0, .03, 2.70), e(a0, 1.55, 2.225)], .009, "holz_braun", 6); t.zug([e(a0, .03, 2.05), e(a0, .78, 2.50)], .007, "holz_braun", 6)


def kette():
    """Lichterkette 8 m zwischen zwei Masten; der rechte Mast gehört zum nächsten Stück."""
    t = Bau("kette"); L = 8.0
    p = [V((-L / 2 + L * i / 24, 0, 4.0 - .55 * (1 - (2 * i / 24 - 1) ** 2))) for i in range(25)]; t.zug(p, .008, "kunststoff_schwarz", 4)
    for i, q in enumerate(p[1:-1]):
        t.drehen([(0, -.12), (.034, -.085), (.036, -.06), (.016, -.03), (0, -.03)], q, "leucht_warm", 10); t.drehen([(.018, -.035), (.018, .005), (0, .005)], q, "kunststoff_schwarz", 8)
        if i % 2 == 0:  # Wimpel dazwischen
            m = ("farbe_rot", "farbe_gelb", "farbe_blau", "farbe_weiss", "farbe_gruen")[i // 2 % 5]; u = p[i + 2] - q; w = [q + u * .15, q + u * .85, q + u * .5 - V((0, 0, .30))]; t.flaeche(w, m); t.flaeche(w[::-1], m)
    t = Bau("kettenmast"); t.rohr((0, 0, 0), (0, 0, 4.15), .055, .045, "holz_braun", 14); t.drehen([(.06, 0), (.07, .04), (0, .10)], (0, 0, 4.15), "gold", 12); t.drehen([(.28, 0), (.28, .22), (.22, .30), (.06, .30)], (0, 0, 0), "quader", 20)


def rad_(name, farbe):
    """Fahrrad, an den Ständer gelehnt."""
    t = Bau(name)
    for x in (-.52, .52):
        t.zug([(x + .335 * math.cos(a), 0, .345 + .335 * math.sin(a)) for a in [i * math.pi / 14 for i in range(29)]], .017, "reifen", 8, False); t.zug([(x + .305 * math.cos(a), 0, .345 + .305 * math.sin(a)) for a in [i * math.pi / 14 for i in range(29)]], .010, "aluminium", 6, False)
        t.drehen([(0, -.04), (.02, -.035), (.02, .035), (0, .04)], (x, 0, .345), "chrom", 10, RX(90).to_3x3())
        for i in range(16):
            a = i * math.pi / 8; t.zug([(x, .02 * (-1) ** i, .345), (x + .3 * math.cos(a), 0, .345 + .3 * math.sin(a))], .0016, "chrom", 3, False)
    A, B, C, S, H = V((-.52, 0, .345)), V((-.09, 0, .29)), V((.36, 0, .72)), V((-.22, 0, .76)), V((.33, 0, .86))
    for a, b, r in ((B, C, .018), (B, S, .016), (S, H, .015), (A, B, .010), (A, S, .009), (C, H, .02)):
        t.zug([a, b], r, farbe, 10)
    for s in (-.05, .05):
        t.zug([C + V((0, s, 0)), V((.44, s, .5)), V((.52, s, .345))], .011, farbe, 8)
    t.zug([H, H + V((-.02, 0, .12))], .012, "chrom", 8); t.zug([(.20, -.28, .97), (.28, -.18, .99), (.31, 0, .98), (.28, .18, .99), (.20, .28, .97)], .011, "chrom", 8)
    for s in (-1, 1):
        t.zug([(.20, s * .28, .97), (.12, s * .29, .965)], .017, "kunststoff_schwarz", 8)
    t.zug([S, S + V((-.04, 0, .16))], .012, "chrom", 8); t.klotz((-.26, 0, .94), (.25, .13, .05), "kunststoff_schwarz", None, .02)
    t.drehen([(.0, -.006), (.09, -.006), (.09, .006), (0, .006)], (-.09, -.05, .29), "chrom", 18, RX(90).to_3x3()); t.zug([(-.09, -.06, .29), (.02, -.07, .16)], .008, "chrom", 6); t.klotz((.02, -.12, .16), (.09, .08, .02), "kunststoff_schwarz", None, .004); t.zug([(-.09, .06, .29), (-.20, .07, .42)], .008, "chrom", 6); t.klotz((-.20, .12, .42), (.09, .08, .02), "kunststoff_schwarz", None, .004)
    for x in (-.52, .52):
        t.zug([(x + .375 * math.cos(a), 0, .345 + .375 * math.sin(a)) for a in [math.radians(20 + i * 14) for i in range(11)]], .02, farbe, 6)
    t.klotz((.62, 0, .80), (.30, .34, .22), "holz_alt", None, .02) if name.endswith("b") else None
    t.zug([(0, 0, .33), (.03, .16, .005)], .009, "chrom", 6)


def kuebel():
    random.seed(77)
    for k, m in enumerate(("bluete_rot", "bluete_gelb", "bluete_rosa")):
        t = Bau("kuebel_%d" % k)
        t.drehen([(.34, 0), (.36, .04), (.46, .50), (.50, .52), (.50, .60), (.44, .60), (.42, .52), (0, .52)], (0, 0, 0), ("quader", "terrakotta", "eiche")[k], 28)
        for _ in range(260):
            a, r = random.uniform(0, 6.28), .5 * math.sqrt(random.random()); t.blatt(V((r * math.cos(a), r * math.sin(a), .58 + (.42 - r * .6) * random.random())), random.uniform(.04, .075), "laub")
        for _ in range(150):
            a, r = random.uniform(0, 6.28), .54 * math.sqrt(random.random()); t.bluete(V((r * math.cos(a), r * math.sin(a), .70 + (.36 - r * .5) * random.uniform(.5, 1.1))), random.uniform(.028, .045), m if random.random() < .75 else "bluete_weiss", 6)


if __name__ == "__main__":
    leer()
    TEILE.clear()
    for k_, f_ in enumerate(("plane_gruen", "plane_rot", "plane_gelb", "plane_blau")):
        stand(k_, f_)
    schirm("schirm_rot", "plane_rot"); schirm("schirm_gruen", "plane_gruen"); kette(); rad_("fahrrad_a", "farbe_blau"); rad_("fahrrad_b", "farbe_rot"); kuebel()
    t = Bau("fahrradstaender")
    for i in range(5):
        t.zug([(-1.2 + i * .6, -.05, 0), (-1.2 + i * .6, -.05, .75), (-1.2 + i * .6, .45, .75), (-1.2 + i * .6, .45, 0)], .022, "stahl_zink", 8)
    schreiben(sys.argv[1])
