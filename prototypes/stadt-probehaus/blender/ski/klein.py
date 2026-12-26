"""Kleinteile des Skigebiets: Schilder, Zäune, Kasse, Glühweinstand, Möbel, Schneemann: python3 blender/ski/klein.py assets/ski/klein.glb
Ursprung am Schnee, Vorderseite nach -y (Godot: +z). Pfosten stecken 0,5 m tief, damit am Hang nichts schwebt."""
import random, sys
from kit import *
from geraet import ski, stock, board, schuh, helm
from haeuser import RX, RY, RZ, T, streifen, bank, becher, flasche, tisch


def pfosten(t, x, y, h, r=.03, mat="stahl_zink"):
    t.rohr((x, y, -.5), (x, y, h), r, r, mat, 12)


def schneehut(t, x, y, z, b, l, h):
    t.huelle([ring(y + l / 2 * q, max(.01, b / 2 * math.sqrt(1 - q * q * .92)), z - .015, z + h * math.sqrt(max(.04, 1 - q * q)), 2.4, x, 14) for q in (.99, .85, .5, 0, -.5, -.85, -.99)][::-1], "schnee_dach")


def haufen(name, b, l, h, keim, n=26):
    t = Modell(name)
    r = random.Random(keim)
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    klumpen = [(r.uniform(-.38, .38) * b, r.uniform(-.38, .38) * l, r.uniform(.10, .26) * b, r.uniform(.10, .24) * h) for _ in range(16)]
    n, stufen, R = n * 2, 20, []
    for k in range(stufen + 1):
        f = max(.006, (k / stufen) ** .85)
        reihe = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x = b / 2 * f * (1 + .10 * math.sin(3 * a + ph[0]) + .07 * math.sin(5 * a + ph[1])) * math.cos(a)
            y = l / 2 * f * (1 + .09 * math.sin(4 * a + ph[2]) + .06 * math.sin(7 * a + ph[3])) * math.sin(a)
            z = h * .82 * (1 - f * f) ** 1.25 - .14 * f ** 3
            z += sum(q * math.exp(-((x - u) ** 2 + (y - w) ** 2) / (m * m)) for u, w, m, q in klumpen) * (1 - f ** 4) # geschaufelte Klumpen
            reihe.append(V((x, y, z)))
        R.append(reihe)
    hoch = max(p.z for q in R for p in q)
    for q in R:
        for p in q:
            p.z *= h * .8 / hoch if p.z > 0 else 1
    t.netz(R, "schnee_haufen", True)
    t.flaeche(R[0], "schnee_haufen", None, True)
    return t


def schilder():
    for n, f in (("blau", "farbe_blau"), ("rot", "farbe_rot"), ("schwarz", "farbe_schwarz")):
        t = Modell("piste_" + n)
        pfosten(t, 0, 0, 2.35, .032, "farbe_orange")
        t.rohr((0, 0, 2.05), (0, 0, 2.35), .034, .034, "farbe_schwarz", 12)
        t.drehen([(0, 0), (.27, 0), (.28, .012), (.27, .024), (0, .024)], (0, -.034, 1.95), f, 32, Matrix.Rotation(math.pi / 2, 3, 'X'))
        t.bild((0, -.062, 1.95), .37, .37, "bild_piste_" + n)
        schneehut(t, 0, -.03, 2.22, .14, .07, .05)
        t = Modell("rand_" + n)
        t.rohr((0, 0, -.5), (0, 0, 1.7), .022, .018, f, 10)
        t.rohr((0, 0, 1.45), (0, 0, 1.7), .024, .022, "farbe_orange", 10)
        t.rohr((0, 0, 1.0), (0, 0, 1.12), .0235, .023, "kunststoff_weiss", 10)
    def wegweiser(name, tafeln, h):
        t = Modell(name)
        t.klotz((0, 0, h / 2 - .25), (.13, .13, h + .5), "holz_balken", None, .012)
        schneehut(t, 0, 0, h, .17, .17, .09)
        for k, (b, dx, g) in enumerate(tafeln):
            z = h - .22 - k * .29
            M = T(0, 0, z) @ RZ(g)
            t.klotz(M @ V((dx, -.09, 0)), (1.12, .03, .25), "holz_alt", M.to_3x3(), .006)
            q = [M @ V((dx + x * .53, -.1075, y * .114)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            t.flaeche(q, b, [(0, 0), (1, 0), (1, 1), (0, 1)])
            t.klotz(M @ V((dx, -.085, .130)), (1.1, .05, .018), "schnee_dach", M.to_3x3(), .006)
    wegweiser("weg_dorf", [("bild_weg_lift", .1, 6), ("bild_weg_verleih", -.1, -8), ("bild_weg_bahn", .05, 3)], 2.6)
    wegweiser("weg_gipfel", [("bild_weg_huette", -.1, 5), ("bild_weg_tal", .12, -10)], 2.4)
    for n in ("langsam", "lawine"):
        t = Modell("tafel_" + n)
        for x in (-.3, .3):
            pfosten(t, x, .02, 2.05, .022)
        t.klotz((0, -.012, 1.55), (.84, .02, 1.04), "aluminium", None, .004)
        t.bild((0, -.0235, 1.55), .80, 1.0, "bild_" + n)
        schneehut(t, 0, -.01, 2.07, .82, .05, .05)
    t = Modell("tafel_einstieg")
    for x in (-.4, .4):
        pfosten(t, x, .02, 2.25, .024)
    t.klotz((0, -.012, 1.6), (.96, .02, 1.28), "aluminium", None, .004); t.bild((0, -.0235, 1.6), .92, 1.25, "bild_einstieg")
    t = Modell("plantafel") # große Pistentafel mit Dach
    for x in (-1.75, 1.75):
        t.klotz((x, 0, 1.25), (.16, .16, 3.5), "holz_balken", None, .012)
        t.klotz((x, .6, .5), (.12, .12, 2.2), "holz_balken", Matrix.Rotation(math.radians(28), 3, 'X'), .01)
    t.klotz((0, 0, 1.70), (3.4, .07, 2.3), "holz_alt", None, .008)
    t.bild((0, -.042, 1.70), 3.25, 2.16, "bild_pistenplan")
    for s in (-1, 1):
        t.klotz((0, s * .36, 3.02), (4.1, .85, .05), "holz_alt", Matrix.Rotation(math.radians(-24 * s), 3, 'X'), .006)
    t.huelle([[V((p.y, p.x, p.z)) for p in ring(x, .74 * f, 3.0, 3.14 + .24 * f, 2.2, 0, 20)][::-1] for x, f in ((-2.1, .7), (-1.95, .96), (0, 1.0), (1.95, .95), (2.1, .7))], "schnee_dach")
    for x in (-1.2, 1.2):
        t.klotz((x, -.12, 2.93), (.5, .07, .05), "leucht_warm", None, .01)
    for n, b, h in (("fahne_blau", .75, 3.2), ("fahne_rot", .75, 3.2)): # Werbefahnen im Bogen
        t = Modell(n)
        t.drehen([(0, -.02), (.3, -.02), (.28, .06), (0, .08)], (0, 0, 0), "stahl_dunkel", 18)
        s = [V((b * .92 * (math.sin(k / 14 * math.pi / 2) if False else (max(0, (k - 9) / 5)) ** 2), 0, .1 + 3.3 * k / 14 - .25 * max(0, (k - 9) / 5) ** 3)) for k in range(15)]
        t.zug(s, .014, "stahl_dunkel", 8)
        R = [[V((p.x + (b - p.x) * u, .05 * math.sin(3 * u + p.z * 1.7), p.z - .02 * u)) for u in (0, .25, .5, .75, 1)] for p in s[2:]]
        m = "bild_banner" if n == "fahne_blau" else "bild_ziel"
        t.netz(R, "farbe_blau" if n == "fahne_blau" else "farbe_rot"); t.netz([[p + V((0, .004, 0)) for p in r][::-1] for r in R], "farbe_blau" if n == "fahne_blau" else "farbe_rot")
        for d, s2 in ((-.01, 1), (.014, -1)): # Schrift senkrecht
            q = [(.18, .62), (.18, 2.5), (.58, 2.5), (.58, .62)]
            u = [(1, 0), (0, 0), (0, 1), (1, 1)]
            q2 = [V((x, .05 * math.sin(3 * x / b + z * 1.7) + d, z)) for x, z in q]
            q3 = [(0, 0), (1, 0), (1, 1), (0, 1)]
            t.flaeche([q2[3], q2[2], q2[1], q2[0]] if s2 > 0 else q2, m, [(.42, 0), (1, 0), (1, 1), (.42, 1)] if s2 > 0 else [(1, 1), (.42, 1), (.42, 0), (1, 0)])


def zaeune():
    t = Modell("netzzaun") # 3 m, durchhängend
    for x in (-1.5,):
        t.rohr((x, 0, -.6), (x, 0, 1.75), .021, .021, "farbe_gelb", 10)
        t.rohr((x, 0, 1.6), (x, 0, 1.78), .023, .023, "farbe_rot", 10)
    R = [[V((-1.5 + 3 * k / 10, .02 + .07 * math.sin(math.pi * k / 10) * (1 - abs(z - .8)), z - .05 * math.sin(math.pi * k / 10) * (z > 1))) for k in range(11)] for z in (.02, .5, 1.0, 1.55)]
    i = t.mat("netz_orange")
    v = [[t.bm.verts.new(p) for p in r] for r in R]
    for a in range(3):
        for k in range(10):
            f = t.bm.faces.new([v[a][k], v[a][k + 1], v[a + 1][k + 1], v[a + 1][k]])
            f.smooth, f.material_index = True, i
            for l in f.loops:
                l[t.uv].uv = (l.vert.co.x, l.vert.co.z)
    for z, r in ((3, .008), (0, .006)):
        t.zug([p + V((0, .003, 0)) for p in R[z]], r, "gummi", 5)
    t = Modell("holzzaun") # 3 m, Halblatten
    t.klotz((-1.5, 0, .35), (.14, .14, 1.7), "holz_balken", None, .015)
    schneehut(t, -1.5, 0, 1.2, .2, .2, .12)
    for z, k in ((.42, .01), (.80, -.015)):
        t.balken((-1.6, -.02, z + k), (1.6, .02, z - k), .05, .15, "holz_alt", fase=.012)
        t.klotz((0, 0, z + .09), (2.8, .055, .035), "schnee_dach", None, .012)
    t = Modell("lawinenzaun") # 4 m Stahlschneebrücke
    for x in (-1.5, 1.5):
        t.balken((x, 0, -.6), (x, 1.5, 3.1), .16, .18, "stahl_dunkel"); t.balken((x, 2.6, -.6), (x, 1.05, 2.1), .13, .13, "stahl_dunkel")
    for k in range(9):
        t.balken((-2, -.05 + .15 * k, .25 + .33 * k), (2, -.05 + .15 * k, .25 + .33 * k), .06, .16, "stahl_dunkel", V((0, -.4, 1)))
        t.klotz((0, -.02 + .15 * k, .35 + .33 * k), (3.8, .08, .05), "schnee_dach", None, .02)
    t = Modell("gatter") # Zugangsschranke
    t.klotz((0, 0, .55), (.26, .95, 1.1), "blech_weiss", None, .06); t.klotz((0, -.1, 1.12), (.27, .6, .05), "blech_rot", None, .02)
    t.klotz((-.0, -.484, .86), (.18, .012, .22), "glas_dunkel", None, .004)
    t.drehen([(0, 0), (.035, 0), (0, .012)], (0, -.485, 1.02), "leucht_gruen", 14, Matrix.Rotation(math.pi / 2, 3, 'X'))
    for g in (0, 120, 240):
        c = V((.16, .1, .82))
        t.rohr(c, c + V((.16 + .30 * abs(math.cos(math.radians(g))) , 0, 0)) + V((0, .0, 0)) if g == 0 else c + V((.12, .38 * math.sin(math.radians(g)), -.34 * abs(math.sin(math.radians(g))))), .017, .017, "chrom", 10)
    schneehut(t, 0, .1, 1.14, .2, .4, .04)


def buden():
    random.seed(3)
    t = Modell("kasse")
    B, L, H = 3.0, 2.6, 2.6
    t.klotz((0, L / 2, .06), (B + .5, L + .5, .36), "beton", None, .03)
    vo = t.wand((-B / 2, 0), (B / 2, 0), .2, H + .2, .12, [(.25, 1.35, 1.15, 2.05), (1.65, 2.75, 1.15, 2.05)], "holz_alt", "taefer")
    t.wand((B / 2, 0), (B / 2, L), .2, H + .2, .12, [(.8, 1.8, 1.15, 2.05)], "holz_alt", "taefer"); t.wand((B / 2, L), (-B / 2, L), .2, H + .2, .12, (), "holz_alt", "taefer"); t.wand((-B / 2, L), (-B / 2, 0), .2, H + .2, .12, [(.8, 1.8, 1.15, 2.05)], "holz_alt", "taefer")
    for s in (-.7, .7):
        t.fenster(vo, s + B / 2 - .55, s + B / 2 + .55, 1.15, 2.05, "blech_anthrazit", 1, 0, None, False)
        t.klotz((s, -.18, 1.12), (1.2, .42, .05), "eiche", None, .008)
        t.klotz((s, -.02, 1.28), (.36, .012, .16), "blech_anthrazit", None, .003)
    t.klotz((0, .55, 1.0), (2.6, .7, .05), "eiche", None, .006)
    for s in (-.7, .7):
        t.klotz((s + .2, .55, 1.24), (.42, .03, .28), "kunststoff_schwarz", None, .008); t.klotz((s + .2, .55, 1.08), (.08, .08, .12), "kunststoff_schwarz", None, .008)
    t.klotz((0, 1.5, H + .1), (1.2, .1, .05), "leucht_warm", None, .01)
    t.klotz((0, -.42, H + .32), (3.1, .12, .72), "blech_anthrazit", None, .02); t.bild((0, -.485, H + .32), 2.3, .67, "bild_kasse")
    t.bild((-1.62, 1.35, 1.55), .82, 1.1, "bild_preise", -90); t.bild((1.62, 1.35 + .75, 1.5), .5, .7, "bild_plakat_0", 90)
    for s in (-1, 1): # Satteldach
        u, o = V((s * (B / 2 + .5), 0, H + .28)), V((0, 0, H + 1.25))
        q = [u + V((0, -.8, 0)), u + V((0, L + .5, 0)), o + V((0, L + .5, 0)), o + V((0, -.8, 0))]
        t.flaeche(q[::-s] if s < 0 else q[::-1], "taefer"); t.flaeche([p + V((0, 0, .1)) for p in (q if s > 0 else q[::-1])], "holz_alt")
        for y in (-.8, L + .5):
            t.balken(u + V((0, y, .04)), o + V((0, y, .04)), .05, .2, "holz_balken")
        t.balken(u + V((0, -.8, .05)), u + V((0, L + .5, .05)), .05, .16, "holz_balken")
        A = u + V((0, -.8 if s < 0 else L + .5, .11)); t.schneedach([A, A + (o - u)], (0, (L + 1.3) * (1 if s < 0 else -1), 0), .30, 6 + s, .2)
        t.zapfen(u + V((0, -.8, 0)), u + V((0, L + .5, 0)), 14, 4 + s, .35)
    t.flaeche([(-B / 2, 0, H + .2), (B / 2, 0, H + .2), (0, 0, H + 1.2)], "holz_alt"); t.flaeche([(B / 2, L, H + .2), (-B / 2, L, H + .2), (0, L, H + 1.2)], "holz_alt")
    t.zug([(0, y, H + 1.42) for y in (-.8, 0, 1, 2, L + .5)], .2, "schnee_dach", 12)

    t = Modell("stand") # Glühweinstand, vorn offen
    B, L, H = 4.2, 2.4, 2.45
    t.klotz((0, L / 2, .06), (B + .2, L + .2, .22), "holz_balken", None, .02)
    t.flaeche([(-B / 2, 0, .175), (B / 2, 0, .175), (B / 2, L, .175), (-B / 2, L, .175)], "holz_deck")
    t.wand((B / 2, .0), (B / 2, L), .1, H, .08, (), "holz_alt", "taefer"); t.wand((B / 2, L), (-B / 2, L), .1, H, .08, (), "holz_alt", "taefer"); t.wand((-B / 2, L), (-B / 2, 0), .1, H, .08, (), "holz_alt", "taefer")
    t.wand((-B / 2, 0), (B / 2, 0), .1, 1.05, .06, (), "holz_alt", "taefer")
    for x in (-B / 2 + .06, B / 2 - .06):
        t.klotz((x, .03, H / 2), (.14, .14, H), "holz_balken", None, .01)
    t.klotz((0, -.08, 1.09), (B + .3, .62, .06), "eiche", None, .012)
    t.klotz((0, -.55, H + .02), (B + .5, .07, .5), "holz_balken", None, .02); t.bild((0, -.59, H + .02), 2.2, .47, "bild_stand")
    for s in (-1, 1):
        u, o = V((0, -.95 if s < 0 else L + .4, H - .12 if s < 0 else H - .02)), V((0, L * .42, H + .95))
        q = [u + V((-B / 2 - .4, 0, 0)), u + V((B / 2 + .4, 0, 0)), o + V((B / 2 + .4, 0, 0)), o + V((-B / 2 - .4, 0, 0))]
        t.flaeche(q if s > 0 else q[::-1], "taefer"); t.flaeche([p + V((0, 0, .1)) for p in (q if s < 0 else q[::-1])], "holz_alt")
        for x in (-B / 2 - .4, B / 2 + .4):
            t.balken(u + V((x, 0, .04)), o + V((x, 0, .04)), .05, .18, "holz_balken")
        A = u + V(((-B / 2 - .4) * (1 if s < 0 else -1), 0, .11)); t.schneedach([A, A + (o - u)], ((B + .8) * (1 if s < 0 else -1), 0, 0), .32, 12 + s, .2)
        t.zapfen(u + V((-B / 2 - .4, 0, 0)), u + V((B / 2 + .4, 0, 0)), 20, 15 + s, .35)
    for x in (-B / 2 - .0, B / 2 + .0):
        t.flaeche([(x, 0, H), (x, L, H), (x, L * .42, H + .9)] if x > 0 else [(x, L, H), (x, 0, H), (x, L * .42, H + .9)], "holz_alt")
    for k in range(16): # Lichterkette an der Traufe
        x = -B / 2 - .3 + k * (B + .6) / 15
        t.drehen([(0, -.05), (.022, -.035), (.024, -.01), (.01, .01)], (x, -1.0, H - .15 - .05 * math.sin(k * math.pi / 2.5) ** 2), "leucht_warm", 8)
    t.zug([(-B / 2 - .3 + k * (B + .6) / 30, -1.0, H - .13 - .05 * math.sin(k * math.pi / 5) ** 2) for k in range(31)], .005, "gummi", 5)
    for x, m, h in ((-1.4, "kupfer", .42), (-.7, "chrom", .36), (0.0, "kupfer", .42)): # Kessel
        t.drehen([(.20, 0), (.23, .03), (.23, h - .04), (.24, h), (.21, h + .01), (.05, h + .09), (0, h + .09)], (x, .55, 1.12), m, 26); t.drehen([(0, 0), (.02, 0), (.028, .03), (0, .045)], (x, .55, 1.12 + h + .085), "kunststoff_schwarz", 12)
        t.zug([(x, .33, 1.2), (x, .26, 1.2), (x, .25, 1.16)], .014, "messing", 8)
    t.klotz((-.2, .6, 1.09), (3.6, .6, .05), "eiche", None, .008)
    for k in range(12):
        becher(t, .75 + (k % 4) * .11, .45 + (k // 4) * .11, 1.12, "gluehwein", random.choice(["farbe_rot", "porzellan", "farbe_blau"]))
    for k in range(5):
        becher(t, -1.6 + k * .75 + random.uniform(-.1, .1), -.22, 1.122, "gluehwein", "farbe_rot")
    for z in (1.5, 1.85):
        t.klotz((0, L - .2, z), (3.8, .26, .03), "eiche", None, .005)
        for k in range(24):
            if random.random() < .8:
                flasche(t, -1.8 + k * .155, L - .2, z + .016, random.choice(["flasche_gruen", "flasche_braun", "flasche_bernstein"]), random.uniform(.24, .32))
    t.bild((1.55, L - .085, 1.35), .001, .001, "bild_speisen"); t.bild((-B / 2 - .005, 1.3, 1.45), .75, 1.0, "bild_speisen", -90)


def moebel():
    random.seed(12)
    t = Modell("stehtisch")
    t.drehen([(.24, -.05), (.25, .0), (.29, .25), (.305, .48), (.29, .72), (.25, .95), (.0, .95)], (0, 0, 0), "holz_braun", 26)
    for z, r in ((.08, .262), (.30, .299), (.66, .299), (.88, .264)):
        t.drehen([(r, z), (r + .008, z), (r + .008, z + .05), (r - .0, z + .05)], (0, 0, 0), "stahl_dunkel", 26, None, False)
    t.drehen([(0, .95), (.40, .95), (.41, .97), (.40, .99), (0, .99)], (0, 0, 0), "eiche", 32)
    for a in (.4, 2.3, 4.4):
        becher(t, .24 * math.cos(a), .24 * math.sin(a), .992, "gluehwein", "farbe_rot" if a < 4 else "porzellan")
    t = Modell("schirm") # großer Sonnenschirm mit Schnee
    t.drehen([(0, -.02), (.42, -.02), (.42, .10), (.38, .12), (0, .12)], (0, 0, 0), "beton", 4, Matrix.Rotation(math.pi / 4, 3, 'Z')); t.rohr((0, 0, .1), (0, 0, 2.75), .03, .03, "holz_fein", 12)
    R = [[V((r * math.cos(2 * math.pi * k / 8), r * math.sin(2 * math.pi * k / 8), z)) for k in range(8)] for r, z in ((1.75, 2.02), (1.75, 2.22), (.95, 2.50), (.04, 2.78))]
    t.netz(R, lambda i, k: "wolle_rot" if k % 2 else "tuch_weiss", True)
    for p in R[1]:
        t.balken((0, 0, 2.70), p + V((0, 0, -.02)), .018, .018, "holz_fein")
    t.huelle([ring(y, 1.15 * math.sqrt(1 - (y / 1.2) ** 2 * .96), 2.40, 2.40 + .50 * math.sqrt(1 - (y / 1.2) ** 2 * .96), 2.0, .1, 18) for y in (1.19, 1.0, .5, 0, -.5, -1.0, -1.19)][::-1], "schnee_dach")
    t = Modell("liege") # Liegestuhl mit Fell
    for s in (-.29, .29):
        t.balken((s, -.62, .06), (s, .62, .92), .03, .055, "holz_fein"); t.balken((s * .9, .62, .02), (s * .9, -.35, .50), .03, .055, "holz_fein")
    for y, z in ((-.60, .08), (.60, .91), (.55, .06), (-.3, .47)):
        t.rohr((-.31, y, z), (.31, y, z), .016, .016, "holz_fein", 10)
    B = [(-.60, .09), (-.35, .20), (-.1, .27), (.12, .38), (.34, .58), (.60, .91)]
    R = [[V((x, y, z - .05 * (1 - (x / .27) ** 2))) for x in (-.27, -.13, 0, .13, .27)] for y, z in B]
    t.netz(R, "wolle_rot"); t.netz([[p + V((0, .0, -.006)) for p in r][::-1] for r in R], "wolle_rot")
    t.netz([[p + V((0, -.012, .02)) for p in r[1:4]] for r in R[2:]], "fell")
    t = Modell("bank"); bank(t, 0, 0, 1.8, 0)
    schneehut(t, .5, 0, .455, .7, .3, .07)
    for v in range(3): # Skiständer im Freien mit abgestellten Paaren
        t = Modell("skistaender_%d" % v)
        for x in (-1.5, 1.5):
            for s in (-1, 1):
                t.balken((x, s * .42, -.05), (x, s * .03, 1.05), .07, .07, "holz_balken")
        for z, y in ((1.0, .06), (.40, .30)):
            for s in (-1, 1):
                t.balken((-1.6, s * y, z), (1.6, s * y, z), .05, .08, "holz_alt")
        for s in (-1, 1):
            for k in range(11):
                if random.random() < .42:
                    continue
                x, m, l = -1.38 + k * .27 + random.uniform(-.03, .03), random.randrange(8), random.uniform(.9, 1.06)
                if v == 2 and random.random() < .45:
                    t.kopie(board(), T(x, s * .33, .74) @ RZ(0 if s > 0 else 180) @ RX(76), None, (lambda m: lambda n, u, w: (u * .96 + (m % 4) * .25, w) if n == "bild_ski" else (u, w))(m))
                    continue
                for q in (0, 1):
                    t.kopie(ski(1.68, False), T(x, s * (.37 + .0), 0) @ RZ(0 if s > 0 else 180) @ RX(15) @ T(0, -.02 - q * .05, .80 * l - .05) @ RZ(180 if q else 0) @ RX(90) @ Matrix.Scale(l, 4), None, streifen(m))
                for q in (.07, .10):
                    t.kopie(stock(), T(x + q, s * .52, -.04) @ RX(16 * s) @ RY(random.uniform(-4, 4)))
        schneehut(t, 0, 0, 1.06, 2.9, .10, .05)
    t = Modell("schlitten")
    for s in (-.19, .19):
        t.zug(bezier([(s, -.52, .02), (s, .35, .02), (s, .52, .10), (s, .56, .24), (s, .46, .32)], 8), .016, "holz_fein", 8); t.zug([(s, -.52, .003), (s, .38, .003)], .012, "stahl_zink", 6)
        for y in (-.32, .2):
            t.balken((s, y, .03), (s * .85, y, .27), .03, .035, "holz_fein")
    for y in (-.32, .2):
        t.balken((-.2, y, .26), (.2, y, .26), .035, .03, "holz_fein")
    for k in range(6):
        t.klotz((-.165 + k * .066, -.04, .29), (.045, .92, .018), "holz_fein", None, .005)
    t.zug(bezier([(-.19, .50, .30), (-.1, .8, .12), (.05, 1.0, .02), (.12, .85, .02), (.19, .50, .30)], 6), .007, "farbe_rot", 6)


def schnee():
    haufen("haufen_a", 4.2, 2.8, 1.2, 1); haufen("haufen_b", 2.6, 2.0, .75, 2); haufen("haufen_c", 7.5, 3.4, 1.9, 3, 34)
    t = Modell("schneemann")
    for z, r, y in ((.42, .52, 0), (1.13, .37, .01), (1.66, .25, 0)):
        t.drehen([(max(.001, r * math.cos(a) * (1 + .02 * math.sin(a * 7))), r * .94 * math.sin(a)) for a in [math.radians(-88 + 176 * k / 14) for k in range(15)]], (0, y, z), "schnee", 26, None, False)
    t.drehen([(.028, 0), (.018, .12), (.002, .25)], (0, -.23, 1.66), "karotte", 12, V((.08, -1, .04)).to_track_quat('Z', 'Y').to_matrix())
    for x in (-.09, .09):
        t.drehen([(0, 0), (.024, .0), (.02, .018), (0, .024)], (x, -.222, 1.75), "kohle", 8, V((x * 2, -1, .3)).to_track_quat('Z', 'Y').to_matrix())
    for k in range(5):
        a = math.radians(-46 + 23 * k); t.drehen([(0, 0), (.014, 0), (0, .016)], (.13 * math.sin(a), -.225 + .012 * abs(math.sin(a)), 1.60 - .05 * math.cos(a)), "kohle", 7, Matrix.Rotation(math.pi / 2, 3, 'X'))
    for z in (1.0, 1.15, 1.30):
        t.drehen([(0, 0), (.026, 0), (.02, .02), (0, .025)], (0, -.36 + abs(z - 1.13) * .22, z), "kohle", 8, Matrix.Rotation(math.pi / 2, 3, 'X'))
    t.drehen([(.24, 0), (.245, .01), (.16, .02), (.155, .20), (.14, .22), (0, .22)], (0, .02, 1.86), "farbe_schwarz", 22); t.drehen([(.163, .02), (.163, .06)], (0, .02, 1.86), "wolle_rot", 22, None, False)
    t.zug([(.27 * math.cos(a), .27 * math.sin(a) - .0, 1.44) for a in [2 * math.pi * k / 20 for k in range(20)]], .045, "wolle_rot", 10, kreis=True); t.zug(bezier([(.12, -.26, 1.43), (.16, -.34, 1.30), (.15, -.42, 1.05)], 6), .045, "wolle_rot", 8, flach=.35)
    for s in (-1, 1):
        t.zug(bezier([(s * .33, 0, 1.2), (s * .62, -.05, 1.36), (s * .88, -.10, 1.62)], 5), .014, "holz_balken", 7)
        for d in (-.1, .1):
            t.zug([(s * .76, -.08, 1.49), (s * .92, -.08 + d, 1.60 + abs(d))], .008, "holz_balken", 6)
    t = Modell("gipfelkreuz")
    t.balken((0, 0, -.8), (0, 0, 5.2), .26, .26, "holz_balken", V((0, 1, 0)), .02); t.balken((-1.35, 0, 3.9), (1.35, 0, 3.9), .22, .22, "holz_balken", fase=.02)
    for x, z, b in ((0, 5.22, .3), (-.75, 4.02, 1.1), (.75, 4.02, 1.1)):
        schneehut(t, x, 0, z, b, .26, .10)
    for x, y in ((3.0, 1.5), (-3.0, 1.5), (0, -3)):
        t.zug([(0, 0, 3.6), (x, y, -.5)], .009, "stahl_dunkel", 6)
    for k in range(14):
        a = k * 2.4; r = .25 + .055 * k
        t.klotz((r * math.cos(a), r * math.sin(a), .05 + .02 * (k % 3)), (.42, .34, .26), "steinwand", Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(.2 * math.sin(k), 3, 'X'), .04)
    t.klotz((0, -.15, 1.5), (.24, .06, .34), "aluminium", None, .01)
    t = Modell("zielbogen") # aufblasbarer Bogen
    t.zug(bezier([(-3.6, 0, -.1), (-3.6, 0, 1.6), (-3.35, 0, 3.1), (-2.3, 0, 3.85), (0, 0, 4.0), (2.3, 0, 3.85), (3.35, 0, 3.1), (3.6, 0, 1.6), (3.6, 0, -.1)], 7), .52, "farbe_rot", 22)
    for s, g in ((-.545, 0), (.545, 180)):
        t.klotz((0, s * .97, 3.98), (4.0, .02, .82), "farbe_rot", None, .004); t.bild((0, s, 3.98), 3.9, .76, "bild_ziel", g)


if __name__ == "__main__":
    leer()
    schilder(); zaeune(); buden(); moebel(); schnee()
    aus(sys.argv[1])
