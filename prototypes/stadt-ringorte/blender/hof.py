"""Bauernhof: Scheune und Stall mit Innenraum, Silos, Hofladen, Feldpflanzen, Kühe, Hühner: python3 blender/hof.py assets/orte/hof.glb"""
from grund import *
from maschinen import haufen


def ballen(t, x, y, z, l=.95, b=.48, h=.38, dreh=0.0, mat="stroh"):
    M = T(x, y, z + h / 2) @ RZ(dreh)
    t.klotz(M @ V((0, 0, 0)), (l, b, h), mat, M.to_3x3(), .03)
    for s in (-.2, .2):
        for z_ in (-h / 2 - .002, h / 2 + .002):
            t.klotz(M @ V((0, s * b, z_)), (l + .01, .012, .006), "farbe_orange", M.to_3x3(), 0)
    for _ in range(14):
        p = M @ V((random.choice([-1, 1]) * l / 2, random.uniform(-b / 2, b / 2), random.uniform(-h / 2, h / 2)))
        t.zug([p, p + V((random.uniform(-.08, .08), random.uniform(-.08, .08), random.uniform(-.05, .05)))], .003, "halm", 3)


def scheune():
    """Holzscheune 14 x 22 m mit offenem Tor, Heuboden, Ballenlager und Werkbank."""
    random.seed(8)
    n = "scheune"
    t, i = Bau(n), Bau(n + "_innen")
    D, ding = daten(n, ["_innen"])
    W, L, H, F = 7.0, 22.0, 4.8, .06
    for a, b in (((-W, 0), (W, 0)), ((W, 0), (W, L)), ((W, L), (-W, L)), ((-W, L), (-W, 0))):
        LL = (V((*b, 0)) - V((*a, 0))).length
        tor = [(W - 2.4, W + 2.4, -1.0, .72)] if a == (-W, 0) or a == (W, L) else []
        t.wand(a, b, -1.0, .7, .35, [(o[0], o[1], F, .7) for o in tor], "feldstein", "feldstein", "feldstein")
    v = t.wand((-W, 0), (W, 0), .7, H, .14, [(W - 2.4, W + 2.4, .7, 4.3), (1.2, 2.2, 1.6, 2.6), (11.8, 12.8, 1.6, 2.6)], "scheunenrot", "scheunenholz", "farbe_weiss")
    r = t.wand((W, 0), (W, L), .7, H, .14, [(3 + k * 5, 4.2 + k * 5, 1.8, 2.8) for k in range(4)], "scheunenrot", "scheunenholz", "farbe_weiss")
    h = t.wand((W, L), (-W, L), .7, H, .14, [(W - 2.4, W + 2.4, .7, 4.3)], "scheunenrot", "scheunenholz", "farbe_weiss")
    l = t.wand((-W, L), (-W, 0), .7, H, .14, [(3 + k * 5, 4.2 + k * 5, 1.8, 2.8) for k in range(4)], "scheunenrot", "scheunenholz", "farbe_weiss")
    for w, f in [(v, (1.2, 2.2, 1.6, 2.6)), (v, (11.8, 12.8, 1.6, 2.6))] + [(w, (3 + k * 5, 4.2 + k * 5, 1.8, 2.8)) for w in (r, l) for k in range(4)]:
        t.fenster(w, *f, "farbe_weiss", 2, 1)
    def tor(y, s_, offen):
        for s in (-1, 1):  # Schiebetore mit Kreuz
            x = s * (1.2 + (2.5 if offen else 0)); yy = y + s_ * .10
            for k in range(8):
                t.klotz((x - 1.05 + k * .3, yy, 2.2), (.29, .05, 4.2), "scheunenrot", None, .005)
            for z in (.2, 2.2, 4.2):
                t.klotz((x, yy + s_ * .04, z), (2.4, .04, .18), "farbe_weiss", None, .006)
            for x_ in (-1.12, 1.12):
                t.klotz((x + x_, yy + s_ * .04, 2.2), (.16, .04, 4.2), "farbe_weiss", None, .006)
            for z0, z1 in ((.3, 2.1), (2.3, 4.1)):
                t.balken((x - 1.05, yy + s_ * .035, z0), (x + 1.05, yy + s_ * .035, z1), .03, .14, "farbe_weiss"); t.balken((x + 1.05, yy + s_ * .035, z0), (x - 1.05, yy + s_ * .035, z1), .03, .14, "farbe_weiss")
        t.klotz((0, y + s_ * .10, 4.42), (10.4, .09, .10), "gusseisen", None, .01)
    tor(0, -1, True); tor(L, 1, False)
    # Mansarddach
    for s in (-1, 1):
        for (x0, z0), (x1, z1), U in (((W + .7, H - .7), (4.4, H + 3.4), 0), ((4.4, H + 3.4), (0, H + 5.4), 0)):
            a, b = V((s * x0, 0, z0)), V((s * x1, 0, z1)); nn = V((s * (z1 - z0), 0, x0 - x1)).normalized(); LL = (b - a).length
            for d, m, f in ((.12, "wellblech", 1), (0, "scheunenholz", -1)):
                q = [a + nn * d + V((0, -.7, 0)), a + nn * d + V((0, L + .7, 0)), b + nn * d + V((0, L + .7, 0)), b + nn * d + V((0, -.7, 0))]
                uv = [(0, 0), (L + 1.4, 0), (L + 1.4, LL), (0, LL)]
                t.flaeche(q if s * f > 0 else q[::-1], m, uv if s * f > 0 else uv[::-1])
            for y in (-.7, L + .7):
                t.balken(a + nn * .06 + V((0, y, 0)), b + nn * .06 + V((0, y, 0)), .05, .24, "farbe_weiss")
            for k in range(9):
                y = .3 + k * (L - .6) / 8; i.balken(a - nn * .09 + V((0, y, 0)), b - nn * .09 + V((0, y, 0)), .12, .18, "scheunenholz")
    t.balken((0, -.7, H + 5.52), (0, L + .7, H + 5.52), .5, .05, "wellblech")
    for y, s in ((0, -1), (L, 1)):  # Giebel mit Heuluke
        q = [(-W, y, H), (W, y, H), (4.4, y, H + 3.4), (0, y, H + 5.4), (-4.4, y, H + 3.4)]
        t.flaeche(q if s < 0 else q[::-1], "scheunenrot"); y2 = y - s * .14; q = [(x, y2, z) for x, _, z in q]; i.flaeche(q[::-1] if s < 0 else q, "scheunenholz")
        t.klotz((0, y + s * .03, H), (14.2, .08, .22), "farbe_weiss", None, .01)
        for a, b in (((-W, H), (-4.4, H + 3.4)), ((-4.4, H + 3.4), (0, H + 5.4)), ((0, H + 5.4), (4.4, H + 3.4)), ((4.4, H + 3.4), (W, H))):
            t.balken((a[0], y + s * .03, a[1]), (b[0], y + s * .03, b[1]), .06, .20, "farbe_weiss")
        t.klotz((0, y + s * .05, H + 2.2), (1.7, .06, 1.9), "farbe_weiss", None, .01); t.klotz((0, y + s * .08, H + 2.2), (1.46, .04, 1.66), "scheunenrot", None, .008)
        for a, b in (((-.7, 1.4), (.7, 3.0)), ((.7, 1.4), (-.7, 3.0))):
            t.balken((a[0], y + s * .11, H + a[1]), (b[0], y + s * .11, H + b[1]), .03, .12, "farbe_weiss")
    t.balken((0, .2, H + 5.1), (0, -1.5, H + 5.1), .16, .2, "scheunenholz"); t.zug([(0, -1.35, H + 5.0), (0, -1.35, H + 3.6)], .012, "halm", 6); t.klotz((0, -1.35, H + 3.5), (.18, .10, .26), "gusseisen", None, .03)
    t.bild((0, -.16, H + .62), 5.0, .83, "bild_hof"); t.klotz((0, -.12, H + .62), (5.2, .06, 1.0), "eiche_dunkel", None, .015)
    for x in (-3.0, 3.0):
        t.laterne((x * 1.75, 0, 3.6), (0, -1, 0), 1.3)
    # --- Innen: Boden, Ständer, Heuboden, Ballen
    i.flaeche([(-W + .14, .14, F), (W - .14, .14, F), (W - .14, L - .14, F), (-W + .14, L - .14, F)], "beton_alt")
    for y in (4.4, 8.8, 13.2, 17.6):
        for x in (-3.4, 3.4):
            i.klotz((x, y, 2.45), (.28, .28, 4.8), "scheunenholz", None, .02)
            for s in (-1, 1):
                i.balken((x, y + s * .1, 3.5), (x, y + s * 1.0, 4.6), .14, .14, "scheunenholz"); 
        i.balken((-W + .14, y, H - .1), (W - .14, y, H - .1), .22, .30, "scheunenholz")
    for s in (-1, 1):  # Heuböden links und rechts
        i.klotz((s * 5.15, 13.2, H + .10), (3.4, 17.3, .08), "scheunenholz", None, .006)
        for k in range(7):
            for q in range(3):
                for z in range((random.randint(3, 4), random.randint(2, 3), 1)[q]):
                    if s > 0 or k > 1:
                        ballen(i, s * (4.1 + q * .98), 6.4 + k * 2.2 + (z % 2) * .1, H + .15 + z * .385, 1.0, 1.9, .38, 0)
    for r_ in range(5):  # Ballenstapel unten hinten rechts, Stufen zum Klettern
        for k in range(9 - r_):
            for q in range(3):
                ballen(i, 6.35 - q * .98 if q < 3 - r_ // 2 else 6.35, 12.4 + k * .52 * 1.9 * .5 * 2 / 1.0 * .52 * 2 * .5 + r_ * .4, F + r_ * .385, .95, .50, .38, random.uniform(-2, 2))
    haufen(i, (-4.9, 18.6, F), 1.9, 2.4, 1.7, "heu", 6, .2, 40, 12)
    for _ in range(420):  # loses Stroh am Boden
        p = V((random.gauss(0, 3.0), random.uniform(.6, 21), F + .008)); a = random.uniform(0, 6.28)
        if abs(p.x) < 6.7:
            i.zug([p, p + V((math.cos(a) * .16, math.sin(a) * .16, random.uniform(0, .02)))], .003, "halm", 3)
    # Werkbank links vorn, Werkzeug, Fässer, Leiter
    i.klotz((-6.3, 3.4, F + .86), (.85, 3.4, .07), "holz_braun", None, .01)
    for y in (1.9, 3.4, 4.9):
        i.klotz((-6.3, y, F + .42), (.75, .09, .84), "holz_braun", None, .01)
    i.klotz((-6.80, 3.4, F + 1.9), (.03, 3.2, 1.3), "holz_alt", None, .006)
    for k, m in enumerate(("handsaw_wood", "wooden_hammer_01", "hatchet")):
        ding(m, -6.35, 2.3 + k * .5, F + (.985, 1.02, .965)[k], 30 + k * 60, 1)
    ding("bench_vice_01", -6.15, 4.6, F + .895, 90, 1); ding("metal_toolbox", -6.3, 3.9, F + .895, 80, 1); ding("drill_press_01", -6.3, 5.8, F, 90, 1); ding("tool_cart", -5.9, 7.2, F, 90, 1); ding("metal_jerrycan", -5.4, 1.2, F, 20, 1); ding("metal_jerrycan", -5.0, 1.25, F, 70, 1)
    ding("wooden_ladder", 6.4, 3.6, F, 90, 1); ding("rusted_spade_01", 6.6, 2.4, F + .5, 0, 1); ding("wooden_broom", 6.6, 1.6, F + .12, 0, 1)
    for k in range(3):
        ding("wine_barrel_01", 6.0, 6.0 + k * 1.0, F, k * 70, 1)
    for k in range(4):
        ding("compost_bags" if k % 2 else "cement_bag", 5.4, 9.3 + k * .7, F, 90, 1)
    for x, y in ((0, 5), (0, 11), (0, 17)):
        pendel(i, x, y, H - .1, .7, "blech_gruen", .24); D["lampen"].append([x, y, 3.8, 8.5, 1.5, .5])
    D["raeume"].append([-W + .14, .14, F, W - .14, L - .14, H + 4.8, .5])
    D["leute"] = [[["m_hemd", "m_blau"], "stehen", -5.3, 3.4, F, 270]]


def stall():
    """Kuhstall 12 x 24 m: Längsseite offen mit Fressgitter, Futtertisch, Boxen."""
    random.seed(21)
    n = "stall"
    t = Bau(n)
    D, ding = daten(n)
    W, L, H = 12.0, 12.0, 3.6  # W halbe Länge
    t.wand((W, 0), (W, L), -.8, H, .25, [(4.5, 7.5, .05, 3.0)], "putz_kalk", "putz_kalk", "beton_glatt"); t.wand((-W, L), (-W, 0), -.8, H, .25, [(4.5, 7.5, .05, 3.0)], "putz_kalk", "putz_kalk", "beton_glatt")
    t.wand((W, L), (-W, L), -.8, 1.5, .25, (), "putz_kalk", "putz_kalk", "beton_glatt")
    for k in range(120):  # Spaceboarding
        t.klotz((-W + .1 + k * .2, L - .1, 2.55), (.13, .03, 2.1), "scheunenholz", None, .004)
    t.klotz((0, L / 2, .0), (2 * W - .5, L - .5, .10), "beton_alt", None, .01)
    for k in range(7):
        x = -W + .15 + k * (2 * W - .3) / 6
        t.klotz((x, .1, H / 2), (.24, .24, H + .1), "eiche_dunkel", None, .015); t.klotz((x, 6.0, H / 2 + .4), (.20, .20, H + 1.2), "eiche_dunkel", None, .015)
        t.balken((x, .1, H), (x, L - .1, H), .14, .22, "eiche_dunkel")
    t.klotz((0, .1, H - .1), (2 * W, .22, .28), "eiche_dunkel", None, .015)
    t.satteldach(2 * W, L, H, 2.4, .9, .6, "wellblech_gruen", .10, "scheunenholz", giebel="scheunenholz", innen="scheunenholz")
    # Futtertisch vorn, Fressgitter, Liegeboxen
    t.klotz((0, 1.2, .25), (2 * W - .6, 1.6, .42), "beton_alt", None, .03); haufen(t, (0, 1.1, .44), 10.6, .55, .34, "heu", 5, .25, 60, 5)
    for z in (.65, 1.25, 1.55):
        t.zug([(-W + .3, 2.1, z), (W - .3, 2.1, z)], .03, "stahl_zink", 8)
    for k in range(47):
        x = -W + .5 + k * .5; t.zug([(x, 2.1, .45), (x + (.10 if k % 2 else -.10), 2.1, 1.55)], .018, "stahl_zink", 6)
    for k in range(15):
        x = -W + 1.2 + k * 1.55
        t.zug([(x, L - .4, .3), (x, L - .4, 1.25), (x, L - 2.0, 1.2), (x, L - 2.4, .9), (x, L - 2.2, .5), (x, L - .4, .45)], .028, "stahl_zink", 8)
    t.klotz((0, L - 1.4, .12), (2 * W - .8, 2.4, .20), "stroh", None, .03)
    for x in (-8, 0, 8):
        t.klotz((x, 5.2, H + .1), (1.3, .16, .08), "blech_weiss", None, .01); t.klotz((x, 5.2, H + .05), (1.2, .10, .02), "leucht_weiss", None, .003); D["lampen"].append([x, 5.0, 3.2, 8, 1.2, .2])
    for k, (x, y, g, m) in enumerate(((-9.2, 2.45, 0, "kuh_b"), (-7.4, 2.5, 4, "kuh_a"), (-4.6, 2.45, -3, "kuh_c"), (-1.6, 2.5, 2, "kuh_a"), (2.0, 2.45, 0, "kuh_b"), (3.9, 2.5, -4, "kuh_a"), (7.6, 2.45, 3, "kuh_c"))):
        D["dinge"].append(["hof/" + m, x, y + 1.15, .05, g, 1])
    for k, x in enumerate((-6.6, -.4, 5.8, 8.9)):
        D["dinge"].append(["hof/kuh_liegend", x + .75, L - 1.7, .22, 180, 1])


def silo(name="silo", r=2.1, h=10.5):
    t = Bau(name)
    for k in range(9):
        z0, z1 = .3 + k * h / 9, .3 + (k + 1) * h / 9; t.drehen([(r, z0), (r + .02, z0 + .03), (r, z0 + .06), (r, z1)], (0, 0, 0), "wellblech", 40, None, False)
    t.drehen([(r + .06, .3 + h), (r * .5, h + 1.15), (.35, h + 1.6), (.35, h + 1.75), (.1, h + 1.9), (0, h + 1.9)], (0, 0, 0), "stahl_zink", 40); t.drehen([(r + .3, -.2), (r + .3, .3), (0, .3)], (0, 0, 0), "beton_alt", 40)
    for s in (-.22, .22):
        t.zug([(s, -r - .16, .4), (s, -r - .16, h + .9)], .022, "stahl_zink", 6)
    for k in range(int(h / .3)):
        t.zug([(-.22, -r - .16, .6 + k * .3), (.22, -r - .16, .6 + k * .3)], .014, "stahl_zink", 6)
    for k in range(8):
        z = 2.6 + k * 1.05; t.zug([(.40 * math.sin(a), -r - .16 - .62 * (1 - math.cos(a)) / 2 * 1.0 - .05, z) for a in [-2.6 + q * .52 for q in range(11)]], .012, "stahl_zink", 5)
    t.zug([(r * .9, -r * .5, .6), (r * .9 + .12, -r * .55, h * .9), (r * .5, -r * .3, h + 1.0)], .09, "stahl_zink", 10)


def kuh(name, fleck, pose="stehen", ton=("fell_weiss", "fell_schwarz")):
    """Kuh, 1,45 m Widerrist. fleck: Keim für das Muster. Kopf bei -y."""
    t = Bau(name)
    q = random.Random(fleck)
    ph = [(q.uniform(1.4, 3.2), q.uniform(1.4, 3.2), q.uniform(1.4, 3.2), q.uniform(0, 6)) for _ in range(5)]
    def farbe(p):
        s = sum(math.sin(p.x * a * 1.6 + b * p.y + c * p.z + d) for a, b, c, d in ph)
        return ton[1] if s > .35 + q.uniform(-.06, .06) else ton[0]
    dz = 0 if pose != "liegen" else -.72
    prof = [(1.02, .06, .98, 1.12), (.99, .20, .80, 1.32), (.90, .27, .68, 1.40), (.70, .315, .60, 1.43), (.45, .35, .55, 1.42), (.15, .375, .53, 1.40), (-.15, .37, .54, 1.39), (-.42, .33, .57, 1.41), (-.62, .28, .60, 1.44), (-.78, .225, .66, 1.42), (-.95, .165, .80, 1.42), (-1.10, .125, .94, 1.44)]
    if pose == "grasen":
        prof += [(-1.24, .11, .88, 1.32), (-1.36, .10, .74, 1.12)]
    else:
        prof += [(-1.24, .115, 1.06, 1.50), (-1.36, .11, 1.16, 1.56)]
    R = []
    for a, b in zip(prof[:-1], prof[1:]):
        for k in range(4):
            f = k / 4; y, w, zu, zo = [a[j] + (b[j] - a[j]) * f for j in range(4)]; R.append(ring(y, w, zu + dz, zo + dz, 2.25, 0, 36))
    R.append(ring(prof[-1][0], prof[-1][1], prof[-1][2] + dz, prof[-1][3] + dz, 2.25, 0, 36)); R = R[::-1]
    t.huelle(R, lambda i, k: farbe(R[min(i, len(R) - 1)][k]))
    # Kopf
    if pose == "grasen":
        K = T(0, -1.38, .92) @ RX(62)
    else:
        K = T(0, -1.36, 1.36 + dz) @ RX(22)
    kopf = [(.12, .10, -.13, .12), (.02, .125, -.15, .14), (-.10, .13, -.15, .145), (-.22, .115, -.14, .125), (-.36, .09, -.13, .08), (-.47, .088, -.125, .045), (-.55, .092, -.12, .03), (-.60, .07, -.10, .0)]
    KR = [[K @ p for p in ring(y, w, zu, zo, 2.3, 0, 24)] for y, w, zu, zo in kopf][::-1]
    t.huelle(KR, lambda i, k: "fell_rosa" if i < 2 else (ton[1] if 6 < k < 18 and i < 5 or fleck % 2 and i > 2 else ton[0]))
    for s in (-1, 1):
        t.drehen([(0, -.02), (.022, 0), (.0, .02)], K @ V((s * .118, -.14, .055)), "tierauge", 10, RY(90).to_3x3())
        t.drehen([(.0, 0), (.016, .0)], K @ V((s * .045, -.603, -.03)), "tierauge", 8, (K @ RX(90)).to_3x3(), False)
        o = [K @ V((s * .11, .0, .06)), K @ V((s * .20, .03, .10)), K @ V((s * .31, .02, .045)), K @ V((s * .20, -.02, .0))]
        t.flaeche(o, ton[1], None, True); t.flaeche(o[::-1], "fell_rosa", None, True)
        t.zug([K @ V((s * .07, .02, .12)), K @ V((s * .14, .0, .17)), K @ V((s * .17, -.05, .22))], [.022, .016, .006], "horn", 8)
    # Beine
    if pose == "liegen":
        for s in (-1, 1):
            t.zug([(s * .24, -.62, .30), (s * .34, -.95, .16), (s * .30, -.60, .06), (s * .28, -.42, .05)], [.12, .075, .05, .045], farbe(V((s, -.6, .8))), 12); t.zug([(s * .28, .72, .34), (s * .46, .35, .20), (s * .48, .72, .07), (s * .46, .95, .06)], [.17, .10, .055, .05], farbe(V((s, .7, .8))), 12)
    else:
        for k, s in enumerate((-1, 1, -1, 1)):
            v = k < 2; w = q.uniform(-.10, .10)
            if v:
                p = [(s * .19, -.62, .95), (s * .20, -.63 + w * .3, .66), (s * .19, -.61 + w * .6, .40), (s * .19, -.62 + w, .14), (s * .19, -.64 + w, .07)]; r = [.14, .085, .058, .045, .055]
            else:
                p = [(s * .20, .72, 1.02), (s * .23, .66 + w * .3, .74), (s * .20, .86 + w * .5, .50), (s * .19, .83 + w, .16), (s * .19, .80 + w, .07)]; r = [.21, .15, .068, .048, .056]
            pf = bezier(p, 5); rr = [r[min(int(i / 5), 4)] + (r[min(int(i / 5) + 1, 4)] - r[min(int(i / 5), 4)]) * ((i % 5) / 5) for i in range(len(pf))]
            t.zug(pf, rr, ton[0] if q.random() < .7 else ton[1], 14); e = V(p[-1]); t.drehen([(.062, 0), (.060, .05), (.05, .085)], V((e.x, e.y - .01, 0)), "huf", 12)
        t.drehen([(0, -.20), (.10, -.17), (.155, -.06), (.15, .06), (.08, .12)], (0, .52, .62), "fell_rosa", 18)
        for sx in (-.06, .06):
            for sy in (-.05, .06):
                t.rohr((sx, .52 + sy, .46), (sx, .52 + sy, .39), .014, .010, "fell_rosa", 8)
    t.zug(bezier([(0, 1.0, 1.34 + dz), (0, 1.10, 1.20 + dz), (.02, 1.09, .8 + dz * .8), (.03, 1.06, .52 + dz * .55)], 5), [.032 - .001 * k for k in range(16)], ton[0], 8); t.drehen([(.01, -.20), (.045, -.12), (.02, .03)], (.03, 1.06, .52 + dz * .55), ton[1], 10)
    for s in (-1, 1):  # Ohrmarken
        t.klotz(K @ V((s * .21, .03, .02)), (.045, .006, .055), "farbe_gelb", K.to_3x3(), .002)


def huhn(name, mat, pick=False):
    t = Bau(name)
    t.huelle([ring(y, w, zu, zo, 2.0, 0, 18) for y, w, zu, zo in ((-.13, .035, .20, .30), (-.10, .06, .165, .30), (-.04, .085, .14, .29), (.04, .085, .14, .275), (.10, .06, .17, .29), (.15, .03, .22, .33), (.20, .012, .27, .37))], mat)
    for s in (-1, 1):
        t.huelle([ring(y, w, zu, zo, 2.0, s * .078, 10) for y, w, zu, zo in ((-.08, .006, .20, .25), (-.03, .018, .165, .27), (.05, .016, .17, .26), (.13, .004, .21, .25))], mat); t.zug([(s * .035, 0, .16), (s * .035, .005, .08), (s * .035, -.005, .008)], .007, "schnabel", 6)
        for a in (-35, 0, 35):
            t.zug([(s * .035, -.005, .008), (s * .035 + .045 * math.sin(math.radians(a)), -.005 - .045 * math.cos(math.radians(a)), .004)], .005, "schnabel", 5)
    for k in range(5):
        a = (k - 2) * 12; t.klotz((math.sin(math.radians(a)) * .05, .20, .35), (.03, .10, .012), mat, (RZ(-a) @ RX(48)).to_3x3(), .003)
    K = V((0, -.17, .36)) if not pick else V((0, -.24, .10))
    t.zug([(0, -.10, .26), V((0, -.14, .32 if not pick else .24)), K], [.045, .034, .028], mat, 12); t.drehen([(0, -.035), (.028, -.015), (.030, .01), (.0, .035)], K, mat, 12)
    d = V((0, -1, -.1)) if not pick else V((0, -.35, -1)); t.zug([K + d * .02, K + d * .055], [.011, .001], "schnabel", 6)
    for k in range(4):
        t.drehen([(.012, 0), (.008, .018), (0, .024)], K + V((0, -.018 + k * .013, .026)), "kamm", 6)
    for s in (-1, 1):
        t.drehen([(0, -.004), (.005, 0), (0, .004)], K + V((s * .027, -.012, .008)), "tierauge", 6, RY(90).to_3x3()); t.drehen([(0, -.025), (.008, -.012), (.004, 0)], K + d * .02 + V((s * .008, 0, -.012)), "kamm", 6)


def felder():
    q = random.Random(4)
    for v in range(2):  # Weizen: Büschel 1 x 1 m
        t = Bau("feld_weizen_%d" % v)
        for _ in range(62):
            x, y, h = q.uniform(-.5, .5), q.uniform(-.5, .5), q.uniform(.74, .92); a, n = q.uniform(0, 6.28), q.uniform(.02, .10)
            d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)) * .0045; p = V((x, y, 0)); k = p + d * n * .6 + V((0, 0, h * .8)); e = p + d * n * 1.5 + V((0, 0, h * .93))
            t.flaeche([p - s, p + s, k + s * .7, k - s * .7], "halm"); f = e + d * .035 + V((0, 0, .01)); w = V((-d.y, d.x, 0)) * .011
            for m in (w, V((0, 0, .010)) + d * .004):
                t.flaeche([k - m * .5, (k + f) / 2 - m, f, (k + f) / 2 + m], "aehre")
            if q.random() < .5:
                b = p + V((0, 0, h * q.uniform(.3, .55))); u = b + V((math.cos(a + 1.5), math.sin(a + 1.5), .6)) * .16; t.flaeche([b - s, b + s, u], "halm")
    t = Bau("feld_mais")  # Reihenstück 1,5 m, sechs Pflanzen
    for k in range(6):
        x, h = -.625 + k * .25 + q.uniform(-.03, .03), q.uniform(1.95, 2.35); p = V((x, q.uniform(-.03, .03), 0)); a0 = q.uniform(0, 3.14)
        t.zug([p, p + V((.01, 0, h * .5)), p + V((.0, .01, h))], [.014, .011, .005], "maisstiel", 5, False)
        for b in range(9):
            z = .25 + b * h * .092; a = a0 + (b % 2) * 3.14 + q.uniform(-.35, .35); l = q.uniform(.50, .72) * (1 - abs(b - 4.5) * .05); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0))
            pr = [(0, 0, .018), (.18, .19, .038), (.45, .28, .040), (.75, .15, .028), (1.0, -.10, .004)]
            t.netz([[p + d * (l * f) + V((0, 0, z + l * g)) - s * w, p + d * (l * f) + V((0, 0, z + l * g - .012)), p + d * (l * f) + V((0, 0, z + l * g)) + s * w] for f, g, w in pr], "maisblatt")
        for b in range(5):
            a = b * 1.26; e = p + V((math.cos(a) * .09, math.sin(a) * .09, h + .20)); t.flaeche([p + V((-.004, 0, h - .04)), p + V((.004, 0, h - .04)), e], "aehre")
        t.zug([p + V((.01, .01, h * .42)), p + V((.05, .03, h * .42 + .11)), p + V((.07, .04, h * .42 + .21))], [.018, .028, .008], "maiskolben", 7)
    t = Bau("feld_sonnenblume")  # Reihenstück 1,5 m, vier Pflanzen
    for k in range(4):
        x, h = -.56 + k * .375 + q.uniform(-.04, .04), q.uniform(1.45, 1.85); p = V((x, q.uniform(-.05, .05), 0)); c = p + V((0, -.09, h))
        t.zug([p, p + V((0, .02, h * .55)), p + V((0, 0, h * .93)), c], [.016, .013, .011, .011], "maisstiel", 6, False)
        for b in range(8):
            a = b * 2.4 + k; z = .3 + b * h * .078; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); l = .30
            t.netz([[p + d * (l * f) + V((0, 0, z + g)) - s * w, p + d * (l * f) + V((0, 0, z + g - .012)), p + d * (l * f) + V((0, 0, z + g)) + s * w] for f, g, w in ((.05, .02, .008), (.35, .09, .10), (.65, .06, .10), (1.0, -.07, .004))], "laub")
        K = T(*c) @ RX(58 + q.uniform(-12, 12)) @ RZ(q.uniform(0, 90))
        t.drehen([(0, -.03), (.10, -.02), (.105, .0), (.085, .014), (0, .022)], c, "kernscheibe", 16, K.to_3x3())
        for lage in range(2):
            for b in range(16):
                a = (b + lage * .5) * math.pi / 8; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); t.flaeche([K @ (d * .085 - s * .012 + V((0, 0, .004 * lage))), K @ (d * .145 - s * .024 + V((0, 0, .012 + .01 * lage))), K @ (d * .20 + V((0, 0, .0 + .018 * lage))), K @ (d * .145 + s * .024 + V((0, 0, .012 + .01 * lage))), K @ (d * .085 + s * .012 + V((0, 0, .004 * lage)))], "bluete_gelb")


def felder_grob():
    """Sparsame Pflanzen für das Innere der Felder; am Rand stehen die genauen aus felder()."""
    q = random.Random(14)
    t = Bau("feld_weizen_oben")
    for _ in range(26):
        x, y, h = q.uniform(-.5, .5), q.uniform(-.5, .5), q.uniform(.76, .92); a = q.uniform(0, 6.28); d = V((math.cos(a), math.sin(a), 0)); p = V((x, y, h - .28)); k = p + d * .04 + V((0, 0, .18)); f = k + d * .06 + V((0, 0, .10)); w = V((-d.y, d.x, 0))
        t.flaeche([p - w * .004, p + w * .004, k], "halm"); t.flaeche([k - w * .006, (k + f) / 2 - w * .012, f, (k + f) / 2 + w * .012], "aehre")
    t = Bau("feld_mais_grob")
    for k in range(6):
        x, h = -.625 + k * .25 + q.uniform(-.04, .04), q.uniform(1.95, 2.35); p = V((x, q.uniform(-.04, .04), 0)); a0 = q.uniform(0, 3.14)
        for b in range(7):
            z = .65 + b * h * .092; a = a0 + (b % 2) * 3.14 + q.uniform(-.35, .35); l = q.uniform(.50, .70); d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * .042
            t.netz([[p + d * (l * f) + V((0, 0, z + l * g)) - w * b_, p + d * (l * f) + V((0, 0, z + l * g)) + w * b_] for f, g, b_ in ((0, 0, .4), (.4, .28, 1.0), (1.0, -.10, .1))], "maisblatt")
        for b in range(3):
            a = b * 2.1; t.flaeche([p + V((-.006, 0, h - .3)), p + V((.006, 0, h - .3)), p + V((math.cos(a) * .09, math.sin(a) * .09, h + .20))], "aehre")
    t = Bau("feld_sonnenblume_grob")
    for k in range(4):
        x, h = -.56 + k * .375 + q.uniform(-.05, .05), q.uniform(1.45, 1.85); p = V((x, q.uniform(-.06, .06), 0)); c = p + V((0, -.09, h))
        for b in range(4):
            a = b * 2.4 + k; d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * .11; z = .75 + b * h * .1; t.flaeche([p + V((0, 0, z)), p + d * .17 + w + V((0, 0, z + .07)), p + d * .32 + V((0, 0, z - .05)), p + d * .17 - w + V((0, 0, z + .07))], "laub")
        K = (T(*c) @ RX(58 + q.uniform(-12, 12))).to_3x3()
        r = lambda n, R_, z: [c + K @ V((R_ * math.cos(j * 2 * math.pi / n), R_ * math.sin(j * 2 * math.pi / n), z)) for j in range(n)]
        A = r(16, .19, .0); t.flaeche([A[j] if j % 2 == 0 else c + (A[j] - c) * .72 for j in range(16)], "bluete_gelb"); t.flaeche(r(8, .09, .012), "kernscheibe")
        t.flaeche([p + V((-.012, 0, h - .5)), p + V((.012, 0, h - .5)), c + V((.008, .02, 0)), c + V((-.008, .02, 0))], "maisstiel")


def kram():
    random.seed(9)
    t = Bau("rundballen")
    t.drehen([(.0, -.6), (.60, -.6), (.66, -.55), (.675, 0), (.66, .55), (.60, .6), (0, .6)], (0, 0, .66), "stroh", 28, RY(90).to_3x3())
    for k in range(9):
        t.drehen([(.679, -.5 + k * .125), (.679, -.49 + k * .125)], (0, 0, .66), "farbe_weiss", 28, RY(90).to_3x3(), False)
    t = Bau("strohballen"); ballen(t, 0, 0, 0)
    t = Bau("huehnerhaus")
    for x in (-.8, .8):
        for y in (.1, 1.5):
            t.klotz((x, y, .3), (.10, .10, .7), "holz_braun", None, .01)
    t.wand((-1, 0), (1, 0), .55, 1.9, .05, [(.3, .75, .6, 1.1), (1.2, 1.75, 1.15, 1.6)], "scheunenrot", "scheunenholz", "farbe_weiss"); t.wand((1, 0), (1, 1.6), .55, 1.9, .05, (), "scheunenrot", "scheunenholz"); t.wand((1, 1.6), (-1, 1.6), .55, 1.9, .05, (), "scheunenrot", "scheunenholz"); t.wand((-1, 1.6), (-1, 0), .55, 1.9, .05, (), "scheunenrot", "scheunenholz")
    t.klotz((0, .8, .56), (2.0, 1.6, .06), "scheunenholz", None, .006); t.satteldach(2.0, 1.6, 1.9, .7, .2, .18, "wellblech", .05, "scheunenholz", giebel="scheunenrot", rinne=False)
    t.klotz((-.47, -.62, .30), (.34, 1.35, .03), "holz_braun", RX(25).to_3x3(), .005)
    for k in range(6):
        t.klotz((-.47, -.12 - k * .2, .53 - k * .093), (.34, .03, .03), "holz_braun", RX(25).to_3x3(), .004)
    t = Bau("maschendraht")  # Zaunfeld 2 m
    t.klotz((-1.0, 0, .65), (.08, .08, 1.45), "scheunenholz", None, .008); t.klotz((0, 0, 1.25), (2.0, .04, .07), "scheunenholz", None, .005); t.klotz((0, 0, .12), (2.0, .03, .16), "scheunenholz", None, .005)
    for k in range(21):
        t.zug([(-1 + k * .1, 0, .2), (-1 + k * .1, 0, 1.23)], .0025, "stahl_zink", 3, False)
    for k in range(10):
        t.zug([(-1, 0, .25 + k * .1), (1, 0, .25 + k * .1)], .0025, "stahl_zink", 3, False)
    t = Bau("traenke")
    t.huelle([[V((x, y, z)) for y, z in ((-.28, .12), (.28, .12), (.40, .62), (-.40, .62))] for x in (-1.2, 1.2)], "stahl_zink"); t.flaeche([(-1.18, -.37, .55), (1.18, -.37, .55), (1.18, .37, .55), (-1.18, .37, .55)], "wasser_ruhig")
    for x in (-.9, .9):
        t.klotz((x, 0, .07), (.10, .7, .16), "holz_braun", None, .01)
    t = Bau("milchkanne"); t.drehen([(.15, 0), (.17, .02), (.17, .42), (.10, .54), (.09, .60), (.12, .62), (.12, .68), (0, .69)], (0, 0, 0), "aluminium", 20)
    for s in (-1, 1):
        t.zug([(s * .10, 0, .53), (s * .19, 0, .50), (s * .175, 0, .40)], .012, "aluminium", 6)
    t = Bau("gatter")  # Weidetor 3,6 m
    for z in (.35, .6, .85, 1.1, 1.35):
        t.zug([(-1.8, 0, z), (1.8, 0, z)], .022, "stahl_zink", 8)
    for x in (-1.8, 0, 1.8):
        t.zug([(x, 0, .3), (x, 0, 1.4)], .025, "stahl_zink", 8)
    for x in (-1.95, 1.95):
        t.klotz((x, 0, .75), (.2, .2, 1.7), "scheunenholz", None, .02)
    t = Bau("hofladen")  # Holzbude mit Auslage
    t.wand((-1.7, 0), (1.7, 0), 0, 2.3, .06, [(.3, 3.1, .95, 2.05)], "scheunenholz", "scheunenholz", "holz_braun"); t.wand((1.7, 0), (1.7, 2.2), 0, 2.3, .06, (), "scheunenholz", "scheunenholz"); t.wand((1.7, 2.2), (-1.7, 2.2), 0, 2.3, .06, (), "scheunenholz", "scheunenholz"); t.wand((-1.7, 2.2), (-1.7, 0), 0, 2.3, .06, (), "scheunenholz", "scheunenholz")
    t.klotz((0, 1.1, .04), (3.4, 2.2, .08), "holz_braun", None, .006); t.klotz((0, -.12, .95), (3.0, .62, .05), "holz_braun", None, .01); t.satteldach(3.4, 2.2, 2.3, .8, .55, .3, "dachziegel_alt", .08, "holz_braun", giebel="scheunenholz", rinne=False)
    for k in range(3):
        for z, tief in ((.98, -.16), (1.38, 1.9)):
            t.klotz((-1.0 + k * 1.0, tief, z + .05), (.8, .42, .10), "holz_alt", None, .006)
            for a in range(12):
                p = V((-1.3 + k * 1.0 + (a % 4) * .2, tief - .12 + (a // 4) * .12, z + .13)); m, r = (("kuerbis", .085), ("tomate", .045), ("wachs", .032), ("karotte", .05), ("farbe_gruen", .05), ("kaese", .06))[k + (3 if z > 1 else 0)]
                t.drehen([(r * .5, -r * .8), (r, -.1 * r), (r * .9, r * .45), (r * .3, r * .8), (0, r * .7)], p, m, 12)
    t.klotz((0, 1.9, 1.35), (3.0, .5, .05), "holz_braun", None, .006); t.klotz((1.2, -.2, 1.05), (.22, .16, .16), "blech_gruen", None, .015)
    t = Bau("feldschild")
    for x in (-.7, .7):
        t.klotz((x, 0, .7), (.07, .07, 1.5), "holz_braun", None, .008)
    for k in range(3):
        t2 = Bau("feldschild_%d" % k)
        for x in (-.7, .7):
            t2.klotz((x, .03, .7), (.07, .07, 1.5), "holz_braun", None, .008)
        t2.klotz((0, -.02, 1.2), (1.6, .04, .58), "holz_braun", None, .008); t2.bild((0, -.045, 1.2), 1.52, .507, "bild_feld_%d" % k)
    TEILE.pop("feldschild")
    t = Bau("tafel_hofladen"); t.klotz((0, 0, .85), (1.1, .05, 1.1), "holz_braun", RX(-6).to_3x3(), .01); t.bild((0, -.032, .85), 1.0, 1.0, "bild_hofladen", 0, 6)
    for x in (-.45, .45):
        t.balken((x, .06, 1.3), (x, .45, 0), .04, .05, "holz_braun"); t.balken((x, .0, .35), (x, -.08, 0), .04, .05, "holz_braun")
    t = Bau("misthaufen"); haufen(t, (0, 0, 0), 2.6, 2.0, 1.4, "mist", 15, .2, 40, 10)
    for k, (b, h) in enumerate(((5.6, 1.2), (4.4, 1.2), (4.4, 1.2))):
        M = [T(0, 2.4, .5), T(-2.8, 0.2, .5) @ RZ(90), T(2.8, .2, .5) @ RZ(90)][k]; t.klotz(M @ V((0, 0, 0)), (b, .2, h), "beton_alt", M.to_3x3(), .02)
    t = Bau("kuerbis"); 
    for k in range(10):
        a = k * math.pi / 5; t.drehen([(0, -.13), (.06, -.12), (.085, 0), (.06, .11), (0, .10)], (.10 * math.cos(a), .10 * math.sin(a), .14), "kuerbis", 10)
    t.zug([(0, 0, .22), (.01, 0, .29), (.04, .01, .32)], [.02, .014, .016], "maisstiel", 7)
    for art, h in (("weizen", .66), ("mais", 1.72), ("sonnenblume", 1.22)):  # Feldinneres: geschlossenes Blätterdach, 4 x 4 m
        t = Bau("lose_decke_" + art)
        R = [[V((x, y, h + .05 * math.sin(x * 1.57 + y * 1.57) + .04 * math.sin(y * 3.14))) for x in (-2, -1, 0, 1, 2)] for y in (-2, -1, 0, 1, 2)]
        t.netz(R, "decke_" + art)
        for g in range(4):
            M = RZ(90 * g); t.flaeche([M @ V((-2, -2, -.3)), M @ V((2, -2, -.3)), M @ V((2, -2, h - .02)), M @ V((-2, -2, h - .02))], "decke_" + art + "_seite")


if __name__ == "__main__":
    leer()
    TEILE.clear()
    scheune(); stall(); silo(); silo("silo_b", 1.7, 8.0)
    kuh("kuh_a", 3); kuh("kuh_b", 12, "stehen"); kuh("kuh_c", 5, "stehen", ("fell_braun", "fell_weiss")); kuh("kuh_grasend", 8, "grasen"); kuh("kuh_grasend_b", 21, "grasen"); kuh("kuh_liegend", 9, "liegen")
    huhn("lose_huhn_weiss", "gefieder_weiss"); huhn("lose_huhn_braun", "gefieder_braun"); huhn("lose_huhn_pickt", "gefieder_braun", True); huhn("lose_huhn_pickt_w", "gefieder_weiss", True)
    felder(); felder_grob(); kram()
    schreiben(sys.argv[1])
