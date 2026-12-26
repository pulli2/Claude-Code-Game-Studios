"""Lastwagen, Traktor, Bagger, Radlader, Muldenkipper, Brecheranlage und Förderbänder: python3 blender/maschinen.py assets/orte/maschinen.glb
Eigene Entwürfe ohne Marken. Vorn ist -y, Ursprung mittig auf dem Boden."""
from grund import *


def bogen(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def profil(t, p, x0, x1, mat, fase=.025):
    """Seitenriss p = [(y, z)] von x0 bis x1 ausgezogen."""
    t.platte(p, x1 - x0, mat, Matrix(((0, 0, 1, x0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), fase)


def rad(t, x, y, r, b, aussen=1, felge="lkw_weiss", stollen=False, loecher=8, fr=None):
    """Rad mit Achse entlang x bei Höhe r; aussen = Vorzeichen der Seite, an der die Felge zu sehen ist."""
    fr = fr or r * .56
    M = RY(90 * aussen).to_3x3()
    c = V((x, y, r))
    h = b / 2
    t.drehen([(fr, -h * .86), (fr * 1.12, -h * .96), (r * .84, -h), (r * .955, -h * .86), (r, -h * .62), (r, h * .62), (r * .955, h * .86), (r * .84, h), (fr * 1.12, h * .96), (fr, h * .86)], c, "reifen", 40, M, False)
    n = 22 if stollen else 44
    for k in range(n):
        a = 2 * math.pi * k / n
        for s in (-1, 1):
            R = RY(90 * aussen) @ RZ(math.degrees(a))
            if stollen:
                D = (R @ RX(s * 38)).to_3x3()
                t.klotz(c + (R @ V((r + .012 * r, s * 0, s * h * .45))), (r * .075, r * .085, h * 1.05), "reifen", D, .006)
            else:
                t.klotz(c + (R @ V((r + .002, .0, s * h * .32))), (.016, r * .10, h * .50), "reifen", R.to_3x3(), 0)
    # Felge: Horn, Schüssel, Nabe, Muttern
    t.drehen([(fr * .98, -h * .8), (fr * .94, h * .2), (fr * .96, h * .72), (fr * 1.03, h * .84), (fr * 1.01, h * .90), (fr * .93, h * .80), (fr * .86, h * .25), (fr * .62, h * .12), (fr * .45, h * .30), (fr * .30, h * .34), (fr * .27, h * .62), (fr * .20, h * .68), (0, h * .68)], c, felge, 32, M, False)
    for k in range(loecher):
        a = 2 * math.pi * (k + .5) / loecher
        t.drehen([(0, 0), (fr * .095, 0)], c + M @ V((fr * .74 * math.cos(a), fr * .74 * math.sin(a), h * .195)), "kunststoff_schwarz", 10, M, False)
        t.drehen([(fr * .045, 0), (fr * .045, .02), (0, .024)], c + M @ V((fr * .375 * math.cos(a), fr * .375 * math.sin(a), h * .33)), "chrom", 6, M)


def zwilling(t, x, y, r, b, s, felge="lkw_weiss"):
    rad(t, x, y, r, b, s, felge)
    M = RY(90 * s).to_3x3()
    t.drehen([(r * .56, -b * .43), (r * .84, -b / 2), (r, -b * .31), (r, b * .31), (r * .84, b / 2), (r * .56, b * .43)], V((x - s * (b + .05), y, r)), "reifen", 32, M, False)


def spiegel(t, x, y, z, s, mat="kunststoff_schwarz"):
    t.zug([(x, y + .05, z + .25), (x + s * .22, y - .02, z + .25)], .018, mat, 8); t.zug([(x, y + .05, z - .32), (x + s * .22, y - .02, z - .30)], .018, mat, 8)
    t.klotz((x + s * .26, y - .02, z), (.20, .09, .62), mat, None, .035); t.klotz((x + s * .26, y + .028, z + .06), (.165, .006, .42), "spiegelglas", None, .002)
    t.klotz((x + s * .26, y + .028, z - .22), (.165, .006, .12), "spiegelglas", None, .002)


def zugmaschine(name, lack, hoch=3.75):
    """Sattelzugmaschine 4x2, Frontlenker mit Schlafkabine."""
    t = Bau(name)
    B, yv = 1.24, -2.95
    # Fahrgestell
    for x in (-.42, .42):
        t.klotz((x, .75, .82), (.09, 5.6, .26), "kunststoff_schwarz", None, .008)
    for y in (-.2, 1.2, 2.4, 3.5):
        t.klotz((0, y, .82), (.78, .12, .2), "kunststoff_schwarz", None, .006)
    for y in (-1.55, 2.25):
        t.rohr((-1.0, y, .52), (1.0, y, .52), .09, .09, "kunststoff_schwarz", 12)
        t.drehen([(.0, -.2), (.19, -.14), (.23, 0), (.19, .14), (0, .2)], (0, y, .52), "kunststoff_schwarz", 16, RX(90).to_3x3())
    for s in (-1, 1):
        rad(t, s * 1.07, -1.55, .52, .32, s); zwilling(t, s * 1.07, 2.25, .52, .29, s)
        # Kotflügel hinten, Tank, Batteriekasten, Luftkessel
        t.netz([[(s * x, 2.25 + .64 * math.cos(math.radians(a)), .54 + .64 * math.sin(math.radians(a))) for x in ((.62, 1.24) if s < 0 else (1.24, .62))] for a in range(10, 171, 16)], "kunststoff_schwarz")
        t.netz([[(s * x, 2.25 + .625 * math.cos(math.radians(a)), .54 + .625 * math.sin(math.radians(a))) for x in ((1.24, .62) if s < 0 else (.62, 1.24))] for a in range(10, 171, 16)], "kunststoff_schwarz")
        t.huelle([ring(y, .30 * f, .62 - .27 * f, .62 + .27 * f, 3.2, s * .90, 24) for y, f in ((-.35, .92), (-.33, 1), (.95, 1), (.97, .92))], "aluminium" if s < 0 else "kunststoff_schwarz")
        for y in (0, .62):
            t.klotz((s * .90, y, .62), (.63, .05, .57), "stahl_dunkel", None, .02)
        profil(t, [(-1.02, .32), (1.55, .32), (1.55, .96), (-1.02, .96)], s * 1.22 - .02, s * 1.22 + .02, lack, .01)
        t.klotz((s * 1.02, 3.72, .74), (.42, .06, .16), "kunststoff_schwarz", None, .01); t.klotz((s * 1.02, 3.76, .74), (.38, .02, .12), "rueckleuchte", None, .004); t.klotz((s * .90, 3.772, .74), (.08, .01, .1), "blinker", None, .002)
    # Kabine
    kab = [(yv + .10, .98), (yv + .01, 1.25), (yv + .00, 1.95), (yv + .10, 2.10), (yv + .36, 3.08), (yv + .62, hoch - .10), (yv + .95, hoch), (-.86, hoch), (-.80, hoch - .06), (-.80, .98)]
    profil(t, kab, -B, B, lack, .07)
    # Radlauf und Stoßfänger
    stf = [(yv - .10, .36), (yv - .14, .62), (yv - .06, 1.02), (yv + .72, 1.02), (yv + .74, .70), (yv + .66, .36)]
    profil(t, stf, -B - .02, B + .02, lack, .06)
    t.klotz((0, yv - .125, .52), (1.5, .04, .22), "kunststoff_schwarz", None, .01)
    for s in (-1, 1):
        t.netz([[(s * x, -1.55 + .66 * math.cos(math.radians(a)), .54 + .66 * math.sin(math.radians(a))) for x in ((.75, 1.27) if s < 0 else (1.27, .75))] for a in range(0, 181, 15)], "kunststoff_schwarz")
        t.klotz((s * .96, yv - .135, .76), (.46, .06, .22), "scheinwerfer", None, .03); t.klotz((s * .96, yv - .148, .76), (.50, .04, .26), "kunststoff_schwarz", None, .02)
        t.klotz((s * 1.17, yv - .12, .76), (.07, .06, .18), "blinker", None, .02); t.klotz((s * .92, yv - .15, .48), (.16, .03, .09), "scheinwerfer", None, .02)
        # Türen, Fenster, Griffe, Stufen
        P = lambda y, z, d=.004: V((s * (B + d), y, z))
        f = [P(yv + .34, 2.10), P(yv + 1.32, 2.10), P(yv + 1.32, 2.95), P(yv + .58, 2.95)]
        t.flaeche(f if s > 0 else f[::-1], "glas_dunkel")
        g = [P(yv + 1.60, 2.40), P(yv + 1.95, 2.40), P(yv + 1.95, 2.85), P(yv + 1.60, 2.85)]
        t.flaeche(g if s > 0 else g[::-1], "glas_dunkel")
        for a, b in ((P(yv + .20, 1.05), P(yv + .20, 1.95)), (P(yv + .20, 1.95), P(yv + .52, 3.02)), (P(yv + 1.40, 1.05), P(yv + 1.40, 3.02)), (P(yv + .52, 3.02), P(yv + 1.40, 3.02))):
            t.zug([a, b], .008, "kunststoff_schwarz", 6)
        t.klotz(P(yv + 1.24, 1.86, .02), (.03, .20, .045), "kunststoff_schwarz", None, .01)
        t.zug([P(yv + 1.50, 1.3, .0), P(yv + 1.50, 1.3, .05), P(yv + 1.50, 2.3, .05), P(yv + 1.50, 2.3, .0)], .014, "chrom", 8)
        for z in (.40, .72):
            t.klotz((s * (B - .10), yv + .98, z), (.24, .42, .04), "aluminium", None, .008)
        spiegel(t, s * B, yv + .28, 2.42, s)
        # Seitenverkleidung hinter der Kabine
        profil(t, [(-.80, 1.0), (-.42, 1.0), (-.42, hoch - .35), (-.80, hoch - .05)], s * 1.20 - .015, s * 1.20 + .015, lack, .01)
    ws = [V((-B + .10, yv + .125, 2.16)), V((B - .10, yv + .125, 2.16)), V((B - .16, yv + .345, 3.0)), V((-B + .16, yv + .345, 3.0))]
    nn = V((0, -1, .27)).normalized() * .012
    t.flaeche([p + nn for p in ws], "glas_dunkel")
    for x in (-.55, .25):  # Wischer
        t.zug([V((x, yv + .10, 2.12)) + nn * 2, V((x + .45, yv + .19, 2.42)) + nn * 2], .012, "kunststoff_schwarz", 6)
    prof = lambda z: yv + (.004 if z > 1.25 else .10 - (z - .98) * .33)
    for k in range(6):  # Kühlergrill
        z = 1.16 + k * .125
        t.klotz((0, prof(z) - .012, z), (1.9 - .02 * k, .05, .07), "kunststoff_schwarz" if k % 2 else "aluminium", None, .015)
    t.klotz((0, yv - .01, 1.45), (1.96, .02, .86), "kunststoff_schwarz", None, .01)
    vis = [(yv + .14, 3.02), (yv - .06, 2.98), (yv - .04, 3.06), (yv + .30, 3.18)]
    profil(t, vis, -B + .04, B - .04, "glas_dunkel", .012)
    for x in (-.8, -.3, .3, .8):
        t.klotz((x, yv + .72, hoch + .02), (.22, .10, .09), "blinker" if abs(x) > .5 else "scheinwerfer", None, .025)
    t.zug([(-1.0, yv + 1.0, hoch), (-1.0, yv + 1.05, hoch + .06), (-.1, yv + 1.05, hoch + .06), (-.1, yv + 1.05, hoch + .06)], .04, "chrom", 10)
    # Dachspoiler, Sattelplatte, Leitungen, Auspuff
    profil(t, [(yv + 1.05, hoch - .02), (-1.0, hoch + .24), (-.84, hoch + .24), (-.84, hoch - .02)], -1.0, 1.0, lack, .03)
    t.drehen([(.46, 0), (.46, .04), (0, .05)], (0, 2.1, 1.05), "gusseisen", 28); t.klotz((0, 2.55, 1.07), (.5, .5, .04), "gusseisen", RX(-6).to_3x3(), .01)
    t.klotz((0, .75, .97), (.8, 1.9, .03), "gitterrost", None, .004)
    for k, m in enumerate(("farbe_rot", "farbe_gelb", "kunststoff_schwarz")):
        t.zug(bezier([(-.2 + k * .2, -.80, 1.9), (-.2 + k * .2, -.5, 1.5), (-.15 + k * .15, -.1, 1.55), (-.1 + k * .1, .5, 1.25)], 8), .016, m, 6)
    t.klotz((-.40, yv - .165, .52), (.52, .008, .11), "papier", None, .002)


def auflieger(name, bild, art="koffer"):
    """Sattelauflieger 13,6 m; Ursprung unter dem Zapfen der Zugmaschine (Sattelplatte y = 2,1 der Zugmaschine)."""
    t = Bau(name)
    y0, y1, B, z0, z1 = -1.35, 12.25, 1.27, 1.16, 3.95
    for x in (-.45, .45):
        t.klotz((x, (y0 + y1) / 2, 1.0), (.10, y1 - y0 - .3, .24), "stahl_dunkel", None, .006)
    for k in range(9):
        t.klotz((0, y0 + .5 + k * 1.55, 1.02), (2.4, .07, .14), "stahl_dunkel", None, .005)
    if art == "koffer":
        t.klotz((0, (y0 + y1) / 2, (z0 + z1) / 2), (2 * B, y1 - y0, z1 - z0), "lkw_weiss", None, .03)
        for s in (-1, 1):
            t.bild((s * (B + .004), (y0 + y1) / 2, (z0 + z1) / 2 + .05), y1 - y0 - .5, z1 - z0 - .28, bild, 90 * s)
            for z in (z0 + .06, z1 - .05):
                t.klotz((s * (B + .004), (y0 + y1) / 2, z), (.03, y1 - y0, .11), "aluminium", None, .006)
        t.klotz((0, y0 - .30, 3.1), (1.7, .55, 1.0), "farbe_weiss", None, .06)
        for k in range(7):
            t.klotz((0, y0 - .585, 2.78 + k * .10), (1.3, .02, .05), "kunststoff_schwarz", None, .004)
    elif art == "mulde":  # Kippmulde mit Schotter
        for si in (-1, 1):
            t.klotz((si * (B - .03), (y0 + y1) / 2, 1.98), (.06, y1 - y0, 1.60), "stahl_blank", None, .01)
            t.klotz((si * B, (y0 + y1) / 2, 2.80), (.16, y1 - y0 + .06, .12), "aluminium", None, .015)
            for k in range(12):
                t.klotz((si * (B + .035), y0 + .15 + k * 1.21, 1.98), (.07, .12, 1.58), "aluminium", None, .01)
        t.klotz((0, (y0 + y1) / 2, 1.20), (2 * B - .1, y1 - y0, .10), "stahl_blank", None, .01)
        t.klotz((0, y0 + .04, 2.02), (2 * B - .06, .08, 1.72), "stahl_blank", None, .01)
        t.klotz((0, y1 - .04, 1.96), (2 * B - .06, .08, 1.56), "lkw_gruen", None, .01)
        t.rohr((0, y0 - .22, 1.0), (0, y0 - .22, 2.9), .13, .13, "stahl_blank", 18)
        t.klotz((0, y0 - .1, 2.85), (.5, .3, .10), "stahl_dunkel", None, .01)
        for k, yy in enumerate((1.0, 5.2, 9.6)):
            haufen(t, (0, yy, 2.12), 1.18, 2.75, .82, "schotterhaufen", 20 + k)
    else:  # Plane oder Holz
        t.klotz((0, (y0 + y1) / 2, z0 - .02), (2 * B, y1 - y0, .12), "holz_alt", None, .008)
        t.klotz((0, y0 + .04, 2.1), (2 * B, .08, 2.0), "stahl_dunkel", None, .01)
        for k in range(5):
            for s in (-1, 1):
                t.klotz((s * (B - .06), y0 + 1.4 + k * 2.75, 2.2), (.09, .12, 2.1), "stahl_zink", None, .008)
        random.seed(8)
        for a in range(3):  # drei Stapel Stämme
            n, r0 = 0, .19
            for lage in range(6):
                for q in range(6 - lage % 2):
                    r = random.uniform(.15, .19)
                    x = -.98 + q * .392 + (lage % 2) * .196
                    yy = y0 + .35 + a * 4.4
                    t.rohr((x, yy, z0 + .24 + lage * .33), (x + random.uniform(-.03, .03), yy + 4.1 + random.uniform(-.1, .1), z0 + .24 + lage * .33), r, r * .9, "rinde", 11)
                    for e, sg in ((yy - .003, -1), (yy + 4.1 + .11, 1)):
                        pass
                    t.drehen([(r * .93, 0), (0, .001)], (x, yy - .002, z0 + .24 + lage * .33), "holz_fein", 11, RX(90).to_3x3(), False)
        for y in (y0 + 2.4, y0 + 6.8, y0 + 11.2):
            t.zug([(-B, y, z0), (-B + .05, y, z0 + 2.0), (0, y, z0 + 2.2), (B - .05, y, z0 + 2.0), (B, y, z0)], .02, "plane_blau", 5, flach=.3)
    for y in (7.6, 8.95, 10.3):
        t.rohr((-1.0, y, .52), (1.0, y, .52), .08, .08, "kunststoff_schwarz", 12)
        for s in (-1, 1):
            rad(t, s * 1.05, y, .52, .38, s, "aluminium", loecher=6)
            t.netz([[(s * x, y + .60 * math.cos(math.radians(a)), .54 + .60 * math.sin(math.radians(a))) for x in ((.82, 1.27) if s < 0 else (1.27, .82))] for a in range(20, 161, 20)], "kunststoff_schwarz")
    for s in (-1, 1):  # Stützen, Unterfahrschutz, Palettenkasten, Heck
        t.klotz((s * .85, 1.95, .62), (.12, .12, 1.0), "stahl_dunkel", None, .01); t.klotz((s * .85, 1.95, .06), (.28, .30, .05), "stahl_dunkel", None, .01)
        for z in (.52, .82):
            t.klotz((s * 1.2, 4.55, z), (.035, 4.6, .12), "aluminium", None, .008)
        for y in (2.6, 4.5, 6.5):
            t.klotz((s * 1.17, y, .82), (.05, .06, .62), "stahl_dunkel", None, .005)
        t.klotz((s * .95, y1 + .01, .88), (.46, .05, .16), "rueckleuchte", None, .015); t.klotz((s * .78, y1 + .025, .88), (.10, .04, .13), "blinker", None, .01)
        if art == "koffer":
            t.klotz((s * .63, y1 + .015, 2.55), (1.22, .05, 2.66), "lkw_weiss", None, .015)
            for x in (.28, .95):
                t.zug([(s * x, y1 + .07, 1.25), (s * x, y1 + .07, 3.86)], .017, "chrom", 8)
                t.klotz((s * x, y1 + .07, 1.75), (.18, .03, .05), "chrom", None, .008)
    t.klotz((0, y1 - .05, .58), (2.4, .10, .12), "aluminium", None, .01)
    t.klotz((0, y1 + .03, .88), (.52, .02, .12), "papier", None, .002)


def traktor():
    t = Bau("traktor")
    L = "traktorgruen"
    for s in (-1, 1):
        rad(t, s * .92, 1.05, .86, .52, s, "felgengelb", True, 8, .47); rad(t, s * .86, -1.45, .62, .42, s, "felgengelb", True, 8, .33)
        t.netz([[(s * x, 1.05 + r * math.cos(math.radians(a)), .86 + r * math.sin(math.radians(a))) for x, r in (((.62, .98), (.95, 1.0), (1.18, .96)) if s < 0 else ((1.18, .96), (.95, 1.0), (.62, .98)))] for a in range(28, 176, 12)], L)
        t.netz([[(s * x, 1.05 + r * math.cos(math.radians(a)), .86 + r * math.sin(math.radians(a))) for x, r in (((1.18, .945), (.95, .985), (.62, .965)) if s < 0 else ((.62, .965), (.95, .985), (1.18, .945)))] for a in range(28, 176, 12)], "kunststoff_schwarz")
        t.netz([[(s * x, -1.45 + .72 * math.cos(math.radians(a)), .64 + .72 * math.sin(math.radians(a))) for x in ((.66, 1.06) if s < 0 else (1.06, .66))] for a in range(20, 150, 14)], "kunststoff_schwarz")
        for z in (.45, .72, .98):
            t.klotz((s * .78, -.18, z), (.34, .30, .035), "gitterrost", None, .006)
        t.klotz((s * .74, -.18, .72), (.04, .34, .62), "kunststoff_schwarz", None, .01)
        spiegel(t, s * .80, -.22, 2.05, s)
        t.klotz((s * 1.02, 2.02, 1.42), (.16, .05, .12), "rueckleuchte", None, .015); t.klotz((s * .30, -2.72, 1.12), (.24, .05, .14), "scheinwerfer", None, .03)
        t.klotz((s * .55, -.42, 2.70), (.18, .10, .10), "scheinwerfer", None, .025)
    t.rohr((-.9, 1.05, .86), (.9, 1.05, .86), .16, .16, "kunststoff_schwarz", 16); t.rohr((-.8, -1.45, .62), (.8, -1.45, .62), .10, .10, "kunststoff_schwarz", 14)
    t.klotz((0, .55, .82), (.62, 1.9, .55), "kunststoff_schwarz", None, .06); t.klotz((0, -1.2, .80), (.46, 2.4, .42), "kunststoff_schwarz", None, .05)
    t.huelle([ring(y, w, zu, zo, 3.4, 0, 28) for y, w, zu, zo in ((-2.70, .30, .92, 1.28), (-2.66, .37, .88, 1.36), (-2.4, .40, .86, 1.44), (-1.4, .42, .88, 1.56), (-.52, .44, .92, 1.66), (-.42, .44, .92, 1.66))], L)
    for k in range(5):
        t.klotz((0, -2.70 + .01 * k, .97 + k * .065), (.46, .03, .03), "kunststoff_schwarz", None, .006)
    for s in (-1, 1):
        t.klotz((s * .425, -1.55, 1.20), (.02, 1.3, .30), "kunststoff_schwarz", RZ(-s * 1.2).to_3x3(), .008)
        t.klotz((s * .43, -1.45, 1.42), (.012, 1.6, .05), "farbe_gelb", RZ(-s * 1.2).to_3x3(), .003)
    t.zug([(.52, -.62, 1.2), (.56, -.60, 1.5), (.56, -.60, 2.55), (.56, -.52, 2.68)], .05, "chrom", 14); t.klotz((.56, -.60, 1.75), (.17, .17, .7), "stahl_dunkel", None, .05)
    # Kabine: Säulen, Scheiben, Dach, Sitz, Lenkrad
    ec = [(-.72, -.40), (.72, -.40), (.78, .45), (.66, 1.30), (-.66, 1.30), (-.78, .45)]
    oc = [(-.62, -.28), (.62, -.28), (.68, .45), (.60, 1.20), (-.60, 1.20), (-.68, .45)]
    for k in range(6):
        a, b = V((*ec[k], 1.28)), V((*oc[k], 2.62))
        c, d = V((*ec[(k + 1) % 6], 1.28)), V((*oc[(k + 1) % 6], 2.62))
        t.balken(a, b, .06, .06, "kunststoff_schwarz")
        t.balken(a, c, .06, .06, "kunststoff_schwarz")
        t.flaeche([a, c, d, b], "glas")
    t.platte([(x * 1.18, .42 + (y - .42) * 1.16) for x, y in oc], .13, L, T(0, 0, 2.62), .05); t.platte([(x * .9, .42 + (y - .42) * .9) for x, y in oc], .10, L, T(0, 0, 2.74), .04)
    t.klotz((0, .45, 1.18), (1.4, 1.6, .10), "kunststoff_schwarz", None, .02)
    t.klotz((0, .62, 1.52), (.50, .48, .14), "polster", None, .05); t.klotz((0, .88, 1.86), (.48, .13, .62), "polster", RX(-8).to_3x3(), .05); t.klotz((0, .62, 1.35), (.30, .30, .22), "kunststoff_schwarz", None, .03)
    t.zug([(0, -.12, 1.3), (0, .10, 1.72)], .035, "kunststoff_schwarz", 10)
    R = Matrix.Translation((0, .12, 1.74)) @ RX(-24)
    t.zug([R @ V((.20 * math.cos(q * math.pi / 12), .20 * math.sin(q * math.pi / 12), 0)) for q in range(24)], .015, "kunststoff_schwarz", 8, True, True)
    t.drehen([(.045, 0), (.05, .06), (.035, .13), (0, .14)], (-.52, .9, 2.86), "blinker", 14)
    for s in (-1, 1):  # Dreipunkt hinten, Frontgewicht
        t.balken((s * .34, 1.55, .62), (s * .44, 2.45, .55), .06, .10, "stahl_dunkel")
    t.balken((0, 1.5, 1.15), (0, 2.35, .98), .05, .07, "stahl_dunkel"); t.klotz((0, -2.86, .72), (.72, .34, .42), "gusseisen", None, .05)


def anhaenger():
    """Zweiachsiger Kipper mit Stroh oder leer."""
    t = Bau("kippanhaenger")
    for y in (-1.45, 1.55):
        t.rohr((-.95, y, .46), (.95, y, .46), .06, .06, "stahl_dunkel", 10)
        for s in (-1, 1):
            rad(t, s * .93, y, .46, .30, s, "felgengelb", loecher=6)
    for x in (-.45, .45):
        t.klotz((x, 0, .86), (.12, 4.6, .16), "stahl_dunkel", None, .01)
    t.klotz((0, 0, 1.0), (2.3, 5.0, .08), "traktorrot", None, .01)
    for s in (-1, 1):
        t.klotz((s * 1.15, 0, 1.45), (.05, 5.0, .85), "traktorrot", None, .01); t.klotz((0, s * 2.5, 1.45), (2.3, .05, .85), "traktorrot", None, .01)
        for k in range(5):
            t.klotz((s * 1.19, -2.4 + k * 1.2, 1.45), (.05, .09, .88), "traktorrot", None, .008)
        t.klotz((s * .9, 2.55, .8), (.2, .04, .12), "rueckleuchte", None, .01)
    t.zug([(-.4, -2.3, .8), (0, -4.0, .55)], .05, "stahl_dunkel", 8); t.zug([(.4, -2.3, .8), (0, -4.0, .55)], .05, "stahl_dunkel", 8)
    t.zug([(.12 * math.cos(q * .52), -4.1 + .12 * math.sin(q * .52), .55) for q in range(12)], .025, "stahl_dunkel", 8, True, True)
    t.rohr((.25, -3.3, 0), (.25, -3.3, .72), .04, .04, "stahl_dunkel", 8)
    haufen(t, (0, 0, 1.05), 1.08, 2.4, .85, "getreide", 7)


def haufen(t, c, rx, ry, h, mat, keim=1, rauh=.12, n=28, m=9):
    """Schüttkegel mit unruhiger Oberfläche."""
    q = random.Random(keim)
    ph = [(q.uniform(0, 6.28), q.randint(2, 7), q.uniform(-1, 1)) for _ in range(6)]
    R = []
    for i in range(m + 1):
        f = 1 - i / m
        z = h * (1 - f ** 1.25) if i < m else h
        R.append([V((c[0] + rx * f * math.cos(a) * w, c[1] + ry * f * math.sin(a) * w, c[2] + z * (1 + .5 * rauh * math.sin(a * 3 + i)) if 0 < i else c[2] - .05)) for a in [2 * math.pi * k / n for k in range(n)] for w in [1 + rauh * sum(s * math.sin(a * o + p + i * .35) for p, o, s in ph) / 2.2 * (1 if i < m else 0)]])
    t.netz(R, mat, True)


def pflug():
    t = Bau("pflug")
    t.balken((-.8, 1.6, .9), (.8, -1.4, .9), .14, .14, "traktorrot")
    for k in range(4):
        f = k / 3
        c = V((-.65 + 1.3 * f, 1.3 - 2.4 * f, 0))
        t.balken(c + V((0, 0, .9)), c + V((0, .15, .25)), .06, .14, "traktorrot")
        t.netz([[c + V((-.10 + .42 * u, -.1 + .55 * u + .05 * w, .02 + .42 * w + .06 * u * w)) + V((.18 * w * w, 0, 0)) for u in (0, .33, .66, 1)] for w in (0, .33, .66, 1)], "stahl_blank")
        t.netz([[c + V((-.10 + .42 * u, -.1 + .55 * u + .05 * w + .012, .02 + .42 * w + .06 * u * w)) + V((.18 * w * w, 0, 0)) for u in (1, .66, .33, 0)] for w in (0, .33, .66, 1)], "stahl_blank")
    t.klotz((.75, -1.6, 1.0), (.9, .10, .5), "traktorrot", None, .02)


def kette(t, x, y0, y1, r, b, mat="stahl_rostig"):
    """Raupenkette mit Platten, Rollen und Rahmen."""
    L = y1 - y0
    U = 2 * L + 2 * math.pi * r
    n = int(U / .17)
    for k in range(n):
        s = k * U / n
        if s < L:
            p, a = (y0 + s, 2 * r), 0
        elif s < L + math.pi * r:
            q = (s - L) / r
            p, a = (y1 + r * math.sin(q), r + r * math.cos(q)), -q
        elif s < 2 * L + math.pi * r:
            p, a = (y1 - (s - L - math.pi * r), 0), math.pi
        else:
            q = (s - 2 * L - math.pi * r) / r
            p, a = (y0 - r * math.sin(q), r - r * math.cos(q)), math.pi - q
        t.klotz((x, p[0], p[1] + .03), (b, .155, .035), mat, Matrix.Rotation(a, 3, 'X'), .004)
        D = Matrix.Rotation(a, 3, 'X')
        t.klotz(V((x, p[0], p[1] + .03)) + D @ V((0, 0, .03)), (b, .025, .035), mat, D, .003)
    t.klotz((x, (y0 + y1) / 2, r + .02), (b * .55, L, r * .9), "maschinengelb_schmutz", None, .03)
    for y in (y0, y1):
        t.drehen([(r * .5, -b * .34), (r * .92, -b * .30), (r * .92, b * .30), (r * .5, b * .34), (0, b * .34)], (x, y, r + .03), "stahl_dunkel", 24, RY(90).to_3x3())
    for k in range(6):
        t.drehen([(.10, -b * .3), (.10, b * .3)], (x, y0 + L * (k + .5) / 6, .14), "stahl_dunkel", 14, RY(90).to_3x3())


def fuehrerhaus(t, x, y, z, b, l, h, mat="maschinengelb"):
    """Kabine mit Glas; Tür links."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.klotz((x + sx * (b / 2 - .04), y + sy * (l / 2 - .04), z + h / 2), (.08, .08, h), "kunststoff_schwarz", None, .015)
    t.klotz((x, y, z + .10), (b, l, .20), mat, None, .02); t.klotz((x, y, z + h + .05), (b + .12, l + .14, .14), mat, None, .04)
    for z_ in (z + .22, z + h - .02):
        t.klotz((x, y, z_), (b - .02, l - .02, .05), "kunststoff_schwarz", None, .008)
    for s in (-1, 1):
        t.klotz((x + s * (b / 2 - .03), y, z + h / 2 + .1), (.012, l - .14, h - .3), "glas", None, 0); t.klotz((x, y + s * (l / 2 - .03), z + h / 2 + .1), (b - .14, .012, h - .3), "glas", None, 0)
    t.klotz((x - b / 2, y + l * .12, z + .55), (.03, l * .62, .7), mat, None, .01)
    t.klotz((x, y + .2, z + .55), (.5, .48, .14), "polster", None, .04); t.klotz((x, y + .44, z + .9), (.48, .12, .6), "polster", RX(-6).to_3x3(), .04); t.klotz((x, y + .2, z + .35), (.35, .35, .25), "kunststoff_schwarz", None, .02)
    for s in (-1, 1):
        t.zug([(x + s * .3, y + .05, z + .5), (x + s * .3, y - .02, z + .78)], .015, "kunststoff_schwarz", 8)
        t.klotz((x + s * (b / 2 - .1), y - l / 2 - .08, z + h + .08), (.16, .08, .11), "scheinwerfer", None, .02)
    t.drehen([(.045, 0), (.05, .07), (.03, .13), (0, .14)], (x, y + l * .3, z + h + .12), "blinker", 12)


def zylinder(t, a, b, r):
    a, b = V(a), V(b)
    m = a.lerp(b, .58)
    t.rohr(a, m, r, r, "maschinengelb_schmutz", 14); t.rohr(m, b, r * .6, r * .6, "chrom", 12)
    for p in (a, b):
        t.rohr(p - V((r * 1.3, 0, 0)), p + V((r * 1.3, 0, 0)), r * .9, r * .9, "stahl_dunkel", 12)


def loeffel(t, M, b, h, mat="stahl_rostig", zaehne=5):
    """Grabgefäß; M setzt Drehpunkt (oben hinten) und Lage, Öffnung nach -y."""
    p = [(.0, .0), (.10, -h * .45), (-.05, -h * .85), (-h * .45, -h * 1.05), (-h * .95, -h * .98)]
    innen = [(-.10, -.06), (-.02, -h * .45), (-.14, -h * .76), (-h * .45, -h * .94), (-h * .93, -h * .92)]
    R = lambda q, x: M @ V((x, q[0], q[1]))
    t.netz([[R(q, x) for x in (-b / 2, b / 2)] for q in p], mat); t.netz([[R(q, x) for x in (b / 2, -b / 2)] for q in innen], mat)
    for s in (-1, 1):
        f = [R(q, s * b / 2) for q in p]
        t.flaeche(f if s < 0 else f[::-1], mat); g = [R(q, s * (b / 2 - .04)) for q in p]
        t.flaeche(g[::-1] if s < 0 else g, mat)
    for k in range(zaehne):
        x = -b / 2 + (k + .5) * b / zaehne
        t.balken(R((-h * .90, -h * .96), x), R((-h * 1.14, -h * .93), x), .10, .06, "stahl_blank", M.to_3x3() @ V((0, 0, 1)))


def bagger():
    t = Bau("bagger")
    G = "maschinengelb"
    for s in (-1, 1):
        kette(t, s * 1.25, -1.75, 1.75, .44, .60)
        t.klotz((s * .75, 0, .62), (.7, 1.5, .3), "stahl_dunkel", None, .03)
    t.drehen([(.85, .8), (.85, 1.05), (0, 1.05)], (0, 0, 0), "stahl_dunkel", 32)
    # Oberwagen leicht gedreht
    M = RZ(24)
    u = Bau("_ober")
    u.klotz((0, .55, 1.32), (2.7, 4.3, .42), G, None, .05)
    u.klotz((0, 2.35, 1.95), (2.75, 1.0, 1.25), G, None, .16); u.klotz((.62, .65, 1.95), (1.45, 2.4, .95), G, None, .07); u.klotz((-.72, 1.35, 1.9), (1.2, 1.0, .85), G, None, .06)
    for k in range(6):
        u.klotz((1.36, .1 + k * .24, 1.95), (.02, .16, .5), "kunststoff_schwarz", None, .006)
    u.klotz((0, 2.872, 2.0), (2.0, .01, .5), "kunststoff_schwarz", None, .004)
    u.zug([(.9, 1.6, 2.4), (.9, 1.6, 2.85), (.9, 1.72, 2.95)], .06, "stahl_dunkel", 12)
    for a, b in (((1.28, -.4, 2.42), (1.28, 1.7, 2.42)), ((1.28, 1.7, 2.42), (-.1, 1.7, 2.42))):
        for z in (.35, .7):
            u.zug([V(a) + V((0, 0, z)), V(b) + V((0, 0, z))], .018, "farbe_gelb", 8)
        for q in (0, .5, 1):
            p = V(a).lerp(V(b), q); u.zug([p, p + V((0, 0, .7))], .018, "farbe_gelb", 8)
    fuehrerhaus(u, -.82, -.55, 1.53, 1.0, 1.75, 1.65)
    # Ausleger, Stiel, Löffel in der Bildebene x = 0,1
    aus_ = [(-.95, 1.55), (-2.2, 3.75), (-3.4, 4.55), (-5.6, 4.35)]
    pro = [(-.75, 1.45), (-1.15, 1.75), (-2.05, 3.55), (-3.25, 4.35), (-5.65, 4.15), (-5.7, 4.42), (-3.4, 4.95), (-2.35, 4.25), (-1.0, 2.0)]
    profil(u, pro, -.05, .35, G, .03)
    profil(u, [(-5.2, 5.05), (-5.55, 4.95), (-5.95, 4.0), (-5.75, 1.75), (-5.55, 1.75), (-5.35, 4.0)], .0, .30, G, .025)
    zylinder(u, (.15, -1.3, 1.45), (.15, -2.9, 4.1), .10); zylinder(u, (.15, -3.0, 4.95), (.15, -5.25, 5.0), .09); zylinder(u, (.15, -5.62, 4.55), (.15, -6.05, 2.35), .08)
    u.balken((.15, -6.05, 2.35), (.15, -5.65, 2.05), .22, .08, "stahl_dunkel"); u.balken((.15, -6.05, 2.35), (.15, -6.0, 1.7), .16, .07, "stahl_dunkel")
    loeffel(u, T(.15, -5.65, 1.78) @ RX(18), 1.3, 1.15)
    for x in (-.02, .32):
        u.zug(bezier([(x, -1.1, 2.1), (x, -2.1, 4.2), (x, -3.3, 4.98), (x, -5.0, 4.8)], 6), .02, "kunststoff_schwarz", 6)
    t.kopie(u, M)
    TEILE.pop("_ober")


def radlader():
    t = Bau("radlader")
    G = "maschinengelb"
    for s in (-1, 1):
        for y in (-1.75, 1.65):
            rad(t, s * 1.12, y, .82, .62, s, "maschinengelb_schmutz", True, 10, .42)
            t.netz([[(s * x, y + .94 * math.cos(math.radians(a)), .84 + .94 * math.sin(math.radians(a))) for x in ((.72, 1.45) if s < 0 else (1.45, .72))] for a in range(35, 146, 12)], G)
    t.klotz((0, -1.7, 1.0), (1.3, 1.9, .7), G, None, .05); t.klotz((0, .0, .95), (.5, 1.4, .5), "stahl_dunkel", None, .04)
    t.klotz((0, 1.75, 1.1), (1.4, 3.0, .7), G, None, .05); t.huelle([ring(y, w, 1.35, zo, 4.0, 0, 28) for y, w, zo in ((.75, .78, 2.25), (.8, .82, 2.3), (2.8, .80, 2.12), (3.2, .72, 1.95), (3.25, .66, 1.85))], G)
    t.klotz((0, 3.28, 1.65), (1.1, .04, .5), "kunststoff_schwarz", None, .01); t.klotz((0, 3.2, .85), (2.3, .4, .5), "gusseisen", None, .05)
    for s in (-1, 1):
        t.klotz((s * .83, 1.9, 1.85), (.02, 1.4, .4), "kunststoff_schwarz", None, .008); t.klotz((s * .85, 3.41, 1.0), (.18, .03, .12), "rueckleuchte", None, .01)
        for z in (.6, .95, 1.3):
            t.klotz((s * .98, -.02, z), (.35, .4, .04), "gitterrost", None, .005)
    fuehrerhaus(t, 0, .05, 1.42, 1.35, 1.45, 1.6)
    t.zug([(.45, 2.2, 2.2), (.45, 2.2, 2.75), (.45, 2.3, 2.85)], .06, "stahl_dunkel", 12)
    for s in (-1, 1):  # Hubarme, Schaufel
        profil(t, [(-1.2, 1.75), (-2.4, 1.35), (-3.45, .42), (-3.6, .62), (-2.5, 1.7), (-1.25, 2.05)], s * .55 - .06, s * .55 + .06, G, .02)
        zylinder(t, (s * .38, -.95, 1.0), (s * .55, -2.35, 1.5), .08)
    zylinder(t, (0, -1.1, 2.0), (0, -2.35, 1.75), .09); t.balken((0, -2.35, 2.0), (0, -2.5, 1.0), .14, .12, G); t.balken((0, -2.5, 1.05), (0, -3.4, .95), .10, .09, "stahl_dunkel")
    loeffel(t, T(0, -3.5, 1.35) @ RX(-8), 2.75, 1.25, "stahl_rostig", 9)
    haufen(t, (0, -4.1, .45), 1.2, .5, .62, "schotterhaufen", 4)


def muldenkipper():
    """Starrrahmenkipper für den Steinbruch, 7 m lang."""
    t = Bau("muldenkipper")
    G = "maschinengelb"
    for s in (-1, 1):
        rad(t, s * 1.35, -2.0, .92, .60, s, "maschinengelb_schmutz", True, 10, .48); rad(t, s * 1.35, 1.75, .92, .60, s, "maschinengelb_schmutz", True, 10, .48)
        M = RY(90 * s).to_3x3()
        t.drehen([(.48, -.3), (.80, -.32), (.92, -.2), (.92, .2), (.80, .32), (.48, .3)], V((s * .68, 1.75, .92)), "reifen", 32, M, False)
        t.klotz((s * .55, 0, 1.15), (.22, 6.2, .40), G, None, .03)
        t.klotz((s * 1.25, -2.0, 2.0), (1.0, 2.0, .10), G, None, .03)
        for z in (.7, 1.1, 1.5):
            t.klotz((s * 1.35, -3.32, z), (.5, .22, .05), "gitterrost", None, .006)
        t.klotz((s * .85, -3.44, 1.62), (.36, .06, .24), "scheinwerfer", None, .03)
        for z in (2.45, 2.85):
            t.zug([(s * 1.7, -2.95, z), (s * 1.7, -1.05, z)], .022, "farbe_gelb", 8)
        for y in (-2.95, -2.0, -1.05):
            t.zug([(s * 1.7, y, 2.0), (s * 1.7, y, 2.85)], .022, "farbe_gelb", 8)
        spiegel(t, s * 1.55, -3.0, 2.8, s)
    for y in (-2.0, 1.75):
        t.rohr((-1.2, y, .92), (1.2, y, .92), .17, .17, "stahl_dunkel", 14)
    t.klotz((0, -3.05, 1.45), (2.1, .75, 1.05), G, None, .08); t.klotz((0, -3.44, 1.45), (1.2, .04, .75), "kunststoff_schwarz", None, .01)
    for k in range(6):
        t.klotz((0, -3.47, 1.15 + k * .12), (1.14, .03, .05), "stahl_dunkel", None, .008)
    t.klotz((0, -3.42, .78), (3.1, .35, .30), "stahl_dunkel", None, .04)
    fuehrerhaus(t, -.75, -2.05, 2.05, 1.35, 1.5, 1.6)
    t.klotz((.85, -2.2, 2.35), (1.0, 1.1, .6), G, None, .06)
    # Mulde: Seitenriss mit Schutzdach über der Kabine
    aussen = [(3.75, 2.25), (.9, 1.55), (-.75, 1.75), (-1.15, 3.55), (-3.25, 3.88), (-3.25, 4.02), (-1.0, 3.95), (3.75, 3.35)]
    profil(t, aussen, -1.75, 1.75, "maschinengelb_schmutz", .04)
    t.flaeche([(-1.60, -.95, 3.97), (1.60, -.95, 3.97), (1.60, 3.72, 3.40), (-1.60, 3.72, 3.40)], "stahl_rostig")
    for s in (-1, 1):
        for y in (-.3, .8, 1.9, 3.0):
            t.klotz((s * 1.78, y, 2.75), (.09, .16, 1.75), "maschinengelb_schmutz", RX(-6).to_3x3(), .015)
        t.balken((s * 1.79, -.95, 3.92), (s * 1.79, 3.75, 3.33), .14, .16, G)
        zylinder(t, (s * .5, -.35, 1.15), (s * .5, .55, 1.75), .11)
    haufen(t, (0, 1.2, 3.52), 1.5, 2.2, .75, "schotterhaufen", 12, .16)


def foerderband():
    """Förderband 16 m, steigt nach +y von 0,9 auf 6,4 m."""
    t = Bau("foerderband")
    a, b = V((0, -7.6, .9)), V((0, 7.6, 6.4))
    d = (b - a).normalized(); n = V((0, -d.z, d.y))
    for s in (-1, 1):
        for h in (0, -.55):
            t.balken(a + V((s * .55, 0, 0)) + n * h, b + V((s * .55, 0, 0)) + n * h, .08, .08, "blech_blau", n)
        for k in range(16):
            p, q = a.lerp(b, k / 16) + V((s * .55, 0, 0)), a.lerp(b, (k + 1) / 16) + V((s * .55, 0, 0))
            t.balken(p + n * (-.55 if k % 2 else 0), q + n * (0 if k % 2 else -.55), .045, .045, "blech_blau", n)
        t.balken(a + V((s * .95, 0, 0)) + n * 1.0, b + V((s * .95, 0, 0)) + n * 1.0, .035, .035, "farbe_gelb", n) if s > 0 else None
    t.klotz((a + b) / 2 + V((.95, 0, 0)) - n * .02, (.5, (b - a).length, .04), "gitterrost", Matrix((V((1, 0, 0)), d, n)).transposed(), .005)
    for k in range(9):
        p = a.lerp(b, k / 8); t.balken(p + V((1.18, 0, 0)), p + V((1.18, 0, 0)) + n * 1.0, .035, .035, "farbe_gelb")
        t.klotz(p + V((.85, 0, -.06)), (.7, .06, .06), "stahl_dunkel", None, .004)
    t.balken(a + V((1.18, 0, 0)) + n * 1.0, b + V((1.18, 0, 0)) + n * 1.0, .035, .035, "farbe_gelb", n)
    t.netz([[a.lerp(b, k / 20) + V((x, 0, 0)) + n * h for x, h in ((-.48, .20), (-.26, .09), (.26, .09), (.48, .20))] for k in range(21)], "foerdergurt")
    t.netz([[a.lerp(b, k / 20) + V((x, 0, 0)) + n * h for x, h in ((.48, .185), (.26, .075), (-.26, .075), (-.48, .185))] for k in range(21)], "foerdergurt")
    random.seed(6)
    for k in range(260):
        p = a.lerp(b, random.random()) + V((random.gauss(0, .13), 0, 0)) + n * .12
        g = random.uniform(.05, .13); t.klotz(p, (g, g * .8, g * .7), "schotterhaufen", (RZ(random.uniform(0, 360)) @ RX(random.uniform(0, 60))).to_3x3(), .012)
    for p in (a, b):
        t.rohr(p - V((.5, 0, 0)) + n * -.08, p + V((.5, 0, 0)) + n * -.08, .19, .19, "foerdergurt", 20)
    for f, w in ((.33, .9), (.80, 1.5)):  # Stützen
        p = a.lerp(b, f)
        for s in (-1, 1):
            t.balken(p + V((s * .55, 0, -.4)), (s * w, p.y, 0), .12, .12, "blech_blau", V((0, 1, 0)))
        t.balken((-w * .85, p.y, p.z * .35), (w * .85, p.y, p.z * .35), .08, .08, "blech_blau"); t.klotz((0, p.y, .1), (2 * w + .7, .7, .25), "beton_alt", None, .02)
    t.klotz(b + V((-.85, -.1, 0)), (.5, .7, .45), "farbe_blau", None, .06)


def brecher():
    """Brecheranlage auf Stützen: Aufgabetrichter, Backenbrecher, Siebkasten, Laufstege, Treppe."""
    t = Bau("brecher")
    G, S = "blech_blau", "stahl_dunkel"
    for x in (-2.6, 2.6):
        for y in (-4.5, 0, 4.5):
            t.klotz((x, y, 2.1), (.30, .30, 4.2), G, None, .02); t.klotz((x, y, .15), (.9, .9, .4), "beton_alt", None, .03)
        for y0, y1 in ((-4.5, 0), (0, 4.5)):
            t.balken((x, y0, .5), (x, y1, 3.9), .10, .10, G); t.balken((x, y1, .5), (x, y0, 3.9), .10, .10, G)
        t.klotz((x, 0, 4.2), (.26, 9.6, .34), G, None, .015)
    for y in (-4.5, 0, 4.5):
        t.klotz((0, y, 4.2), (5.4, .26, .30), G, None, .015)
    t.klotz((0, 0, 4.42), (6.8, 10.8, .06), "gitterrost", None, .006)
    # Trichter aus Stahlplatten
    u, o = [(-.8, -3.4), (.8, -3.4), (.8, -1.4), (-.8, -1.4)], [(-2.3, -5.6), (2.3, -5.6), (2.3, -.6), (-2.3, -.6)]
    for k in range(4):
        a, b, c, d = V((*u[k], 5.2)), V((*u[(k + 1) % 4], 5.2)), V((*o[(k + 1) % 4], 7.4)), V((*o[k], 7.4))
        t.flaeche([a, b, c, d], "maschinengelb_schmutz"); t.flaeche([d, c, b, a], "stahl_rostig")
        t.balken(c, d, .16, .16, "maschinengelb"); t.balken(a, d, .10, .10, "maschinengelb")
        t.balken((a + b) / 2, (c + d) / 2, .10, .10, "maschinengelb")
    haufen(t, (0, -3.0, 6.0), 1.6, 1.8, 1.0, "schotterhaufen", 21, .18)
    t.klotz((0, -2.4, 4.85), (1.7, 2.1, .8), S, None, .03)
    # Brecher mit Schwungrädern
    profil(t, [(-1.2, 4.5), (1.6, 4.5), (1.9, 5.6), (1.0, 6.5), (-.4, 6.5), (-1.2, 5.4)], -1.0, 1.0, "maschinengelb", .05)
    for s in (-1, 1):
        t.drehen([(.2, 0), (.2, .24), (0, .24)], (s * 1.0, .9, 5.7), S, 16, RY(90 * s).to_3x3())
        t.drehen([(.72, .06), (.86, .06), (.86, .26), (.72, .26)], (s * 1.05, .9, 5.7), "maschinengelb", 36, RY(90 * s).to_3x3(), False); t.drehen([(.72, .26), (.72, .06)], (s * 1.05, .9, 5.7), "maschinengelb", 36, RY(90 * s).to_3x3(), False)
        for q in range(6):
            a = q * math.pi / 3; t.balken((s * 1.2, .9, 5.7), (s * 1.2, .9 + .75 * math.cos(a), 5.7 + .75 * math.sin(a)), .09, .05, "maschinengelb", V((1, 0, 0)))
    t.klotz((-1.9, 2.6, 4.9), (.8, 1.3, .8), "blech_gruen", None, .08); t.klotz((-1.2, 1.7, 5.3), (.12, 1.9, .5), "farbe_gelb", RX(-28).to_3x3(), .02)
    # Siebkasten hinten, Rutschen
    profil(t, [(2.6, 5.2), (5.6, 4.5), (5.6, 5.7), (2.6, 6.4)], -1.2, 1.2, "maschinengelb", .03)
    for k in range(7):
        t.klotz((0, 2.9 + k * .42, 6.38 - k * .098), (2.3, .06, .08), S, None, .005)
    for x, y, g in ((0, 5.9, 0), (-1.9, 3.6, 90), (1.9, 3.6, -90)):
        M = T(x, y, 4.35) @ RZ(g) @ RX(40)
        t.klotz(M @ V((0, 0, 0)), (.9, 1.5, .05), "stahl_rostig", M.to_3x3(), .006)
        for s in (-1, 1):
            t.klotz(M @ V((s * .45, 0, .15)), (.05, 1.5, .35), "stahl_rostig", M.to_3x3(), .006)
    # Geländer, Treppe, Schaltkabine
    r = [(-3.35, -5.35), (3.35, -5.35), (3.35, 5.35), (-3.35, 5.35), (-3.35, -4.0)]
    for a, b in zip(r[:-1], r[1:]):
        a, b = V((*a, 4.45)), V((*b, 4.45)); n = round((b - a).length / 1.35)
        for k in range(n + 1):
            p = a.lerp(b, k / n); t.klotz(p + V((0, 0, .55)), (.05, .05, 1.1), "farbe_gelb", None, .006)
        for z in (.55, 1.08):
            t.zug([a + V((0, 0, z)), b + V((0, 0, z))], .022, "farbe_gelb", 8)
        t.balken(a + V((0, 0, .08)), b + V((0, 0, .08)), .02, .14, "farbe_gelb")
    for s in (0, .8):
        t.balken((-3.45 - s, -4.9, 4.4), (-3.45 - s, -4.9 + 5.6, .05), .05, .24, G); 
        for z in (.5, 1.0):
            t.zug([(-3.45 - s, -4.9, 4.4 + z), (-3.45 - s, .7, .05 + z)], .02, "farbe_gelb", 8)
        for q in range(6):
            p = V((-3.45 - s, -4.9 + q * 1.12, 4.4 - q * .87)); t.zug([p, p + V((0, 0, 1.0))], .02, "farbe_gelb", 8)
    for k in range(21):
        t.klotz((-3.85, -4.75 + k * .267, 4.26 - k * .2075), (.78, .26, .035), "gitterrost", None, .004)
    t.klotz((2.2, -.2, 5.6), (1.7, 2.0, 2.3), "blech_weiss", None, .03); t.klotz((2.2, -1.215, 5.9), (1.3, .03, .9), "glas_dunkel", None, .005); t.klotz((2.2, -.2, 6.8), (1.9, 2.2, .10), "blech_blau", None, .02)
    t.klotz((3.06, -.2, 5.45), (.03, .8, 1.95), "blech_blau", None, .01)


def container():
    """Bürocontainer 6 x 2,45 m."""
    t = Bau("buerocontainer")
    t.klotz((0, 1.225, 1.42), (6.0, 2.45, 2.55), "blech_creme", None, .02)
    for x in (-2.95, 2.95):
        for y in (.05, 2.4):
            t.klotz((x, y, 1.4), (.14, .14, 2.8), "blech_anthrazit", None, .015)
    for z in (.12, 2.72):
        for y in (.05, 2.4):
            t.klotz((0, y, z), (6.0, .14, .18), "blech_anthrazit", None, .012)
        for x in (-2.95, 2.95):
            t.klotz((x, 1.225, z), (.14, 2.4, .18), "blech_anthrazit", None, .012)
    for x, b in ((-1.8, 1.3), (1.7, 1.6)):
        t.klotz((x, -.01, 1.65), (b, .06, 1.05), "farbe_weiss", None, .01); t.klotz((x, -.045, 1.65), (b - .14, .01, .91), "glas_dunkel", None, 0); t.klotz((x, -.05, 1.65), (.05, .02, .95), "farbe_weiss", None, .003)
    t.klotz((-.1, -.02, 1.22), (.95, .06, 2.05), "blech_anthrazit", None, .01); t.klotz((-.1, -.055, 1.75), (.55, .01, .7), "glas_dunkel", None, 0); t.zug([(.26, -.05, 1.15), (.26, -.12, 1.15), (.14, -.12, 1.15)], .012, "chrom", 8)
    for k in range(2):
        t.klotz((-.1, -.35 - k * .3, .07 - k * .0 + (.12 if k == 0 else 0)), (1.3, .34, .16 if k else .20), "gitterrost", None, .008)
    t.bild((1.7, -.055, 2.42), 1.4, .30, "bild_bruch_buero")


def waage():
    """Fahrzeugwaage 16 m mit Anzeige."""
    t = Bau("waage")
    t.klotz((0, 0, .02), (3.6, 17.0, .20), "beton_alt", None, .02)
    for k in range(8):
        t.klotz((0, -7.0 + k * 2.0, .14), (3.0, 1.97, .06), "stahl_dunkel", None, .008)
    for s in (-1, 1):
        t.klotz((s * 1.62, 0, .24), (.12, 16.2, .22), "farbe_gelb", None, .02)
        t.klotz((0, s * 8.9, .06), (3.2, 1.2, .16), "beton_alt", RX(s * -5).to_3x3(), .02)
    t.klotz((2.3, -3.0, 1.3), (.14, .14, 2.6), "stahl_dunkel", None, .01); t.klotz((2.3, -3.05, 2.4), (1.3, .16, .75), "farbe_gelb", None, .02); t.bild((2.3, -3.14, 2.4), 1.25, .70, "bild_waage")
    t.klotz((2.3, -3.05, 1.72), (.95, .16, .40), "kunststoff_schwarz", None, .02); t.bild((2.3, -3.14, 1.72), .85, .30, "leuchtbild_waage_zahl")


def bruchteile():
    random.seed(40)
    for n, m, k in (("haufen_fein", "sandhaufen", 3), ("haufen_kies", "kies", 9), ("haufen_grob", "schotterhaufen", 14)):
        t = Bau(n); haufen(t, (0, 0, -.1), 5.2, 5.2, 3.5, m, k, .10, 48, 14)
        if n == "haufen_grob":
            for _ in range(170):
                a, r = random.uniform(0, 6.28), random.uniform(1.5, 6.4); g = random.uniform(.12, .42)
                z = max(0, 3.5 * (1 - (min(r / 5.2, 1)) ** 1.25)) ; t.klotz((r * math.cos(a), r * math.sin(a), z), (g, g * .8, g * .65), "schotterhaufen", (RZ(random.uniform(0, 360)) @ RX(random.uniform(0, 50))).to_3x3(), g * .16)
    t = Bau("betonblock")
    t.klotz((0, 0, .4), (1.6, .8, .8), "beton_alt", None, .03)
    for s in (-1, 1):
        t.drehen([(.12, 0), (.12, .10), (0, .12)], (s * .4, 0, .79), "beton_alt", 14)
    t = Bau("steinplatten")  # gesägte Granitblöcke auf Hölzern
    for k in range(3):
        for z in range(2):
            t.klotz((-1.5 + k * 1.5, 0, .10 + .30 + z * .68), (1.35, 1.9, .58), "granit" if (k + z) % 2 else "beton_glatt", RZ(random.uniform(-3, 3)).to_3x3(), .015)
            for y in (-.6, .6):
                t.klotz((-1.5 + k * 1.5, y, .05 + z * .68), (1.3, .10, .10), "holz_alt", None, .006)
    t = Bau("absperrung")
    for s in (-1, 1):
        t.balken((s * .9, -.3, 0), (s * .9, 0, 1.0), .05, .05, "stahl_zink"); t.balken((s * .9, .3, 0), (s * .9, 0, 1.0), .05, .05, "stahl_zink")
    for q in range(10):
        t.klotz((-1.0 + (q + .5) * .2, -.02, .92), (.2, .03, .16), "farbe_rot" if q % 2 else "farbe_weiss", None, 0)
    t = Bau("bruchtafel")
    for x in (-1.7, 1.7):
        t.klotz((x, .05, 1.35), (.12, .12, 2.7), "stahl_zink", None, .01)
    t.klotz((0, -.03, 1.95), (3.9, .05, 1.95), "aluminium", None, .01); t.bild((0, -.058, 1.95), 3.84, 1.92, "bild_bruch_tafel")


if __name__ == "__main__":
    leer()
    TEILE.clear()
    for k, l in enumerate(("lkw_rot", "lkw_blau", "lkw_weiss", "lkw_gruen")):
        zugmaschine("zug_" + l[4:], l, 3.75 if k % 2 else 3.6)
    for k in (0, 2, 3):
        auflieger("auflieger_%d" % k, "bild_lkw_%d" % k)
    auflieger("auflieger_holz", "", "holz"); auflieger("auflieger_mulde", "", "mulde")
    traktor(); anhaenger(); pflug(); bagger(); radlader(); muldenkipper(); foerderband(); brecher(); container(); waage(); bruchteile()
    schreiben(sys.argv[1])
