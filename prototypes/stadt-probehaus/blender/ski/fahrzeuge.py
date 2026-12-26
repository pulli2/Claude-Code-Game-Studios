"""Schneemobil, Pistenraupe und Schneekanonen: python3 blender/ski/fahrzeuge.py assets/ski/fahrzeuge.glb
Fahrtrichtung +y (Godot: -z), Ursprung am Boden in der Mitte. Bewegliche Teile sind eigene Netze (dreh_, kipp_)."""
import sys
from kit import *


def schneemobil():
    t = Modell("schneemobil")
    glatt = lambda st, k=4: [ring(*[a + (b - a) * (f / k) for a, b in zip(st[i], st[i + 1])]) for i in range(len(st) - 1) for f in range(k)] + [ring(*st[-1])]
    # Haube: Bug, Luftschlitze, Übergang zur Scheibe (y, halbe Breite, unten, oben, Eckigkeit)
    hau = [(1.40, 0.16, 0.40, 0.50, 2.4), (1.33, 0.31, 0.34, 0.60, 2.6), (1.15, 0.42, 0.29, 0.72, 2.8), (0.85, 0.475, 0.26, 0.84, 2.9), (0.55, 0.47, 0.25, 0.93, 2.8), (0.32, 0.42, 0.26, 0.97, 2.7), (0.16, 0.33, 0.30, 0.95, 2.6)]
    n = 28
    def farbe(i, k):
        w = 360 * (k + .5) / n
        if 205 < w < 335:
            return "kunststoff_schwarz"
        if (w < 32 or w > 335 or 148 < w < 205):
            return "kunststoff_schwarz" if 9 < i < 17 and (w < 20 or 160 < w < 200) else "lack"
        return "blech_anthrazit" if 78 < w < 102 and i > 6 else "lack"
    t.huelle(glatt(hau)[::-1], farbe)
    for s in (-1, 1): # kantige Seitenteile und Bugbügel
        M = Matrix.Translation((s * 0.452, 0, 0)) @ Matrix.Rotation(math.radians(-7 * s), 4, 'Y') @ Matrix(((0, 0, s, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        t.platte([(1.17, 0.47), (0.98, 0.72), (0.62, 0.86), (0.20, 0.90), (0.10, 0.78), (0.40, 0.69), (0.60, 0.50), (0.92, 0.42)], 0.04, "lack", M, 0.010)
        t.platte([(0.02, 0.76), (0.36, 0.665), (0.55, 0.47), (0.86, 0.39), (0.80, 0.33), (0.38, 0.31), (0.05, 0.42)], 0.034, "kunststoff_schwarz", M, 0.008)
        t.platte([(0.93, 0.66), (0.66, 0.79), (0.28, 0.84), (0.60, 0.745), (0.80, 0.63)], 0.046, "blech_weiss", M, 0.004)
        t.zug(bezier([(s * 0.13, 1.30, 0.36), (s * 0.20, 1.47, 0.40), (s * 0.17, 1.52, 0.50), (0, 1.53, 0.52)], 6), 0.016, "stahl_dunkel", 10)
    for s in (-1, 1): # Lüftungsgitter, Scheinwerfer, Zierstreifen
        for k in range(5):
            t.klotz((s * 0.488, 0.30 + k * 0.05, 0.50), (0.02, 0.018, 0.17), "kunststoff_schwarz", Matrix.Rotation(math.radians(20), 3, 'X'), 0.003)
        t.drehen([(0, 0), (0.075, 0), (0.085, -0.03), (0.09, -0.08)], (s * 0.16, 1.235, 0.655), "scheinwerfer", 20, V((0, 1, 0.42)).to_track_quat('Z', 'Y').to_matrix(), False)
        t.drehen([(0.075, 0.0), (0.095, 0.004), (0.095, -0.05)], (s * 0.16, 1.24, 0.655), "kunststoff_schwarz", 20, V((0, 1, 0.42)).to_track_quat('Z', 'Y').to_matrix(), False)
        t.zug(bezier([(s * 0.10, 1.36, 0.575), (s * 0.17, 1.1, 0.74), (s * 0.20, 0.8, 0.855), (s * 0.19, 0.5, 0.945)], 6), 0.012, "blech_weiss", 8, flach=.6)
    # Scheibe
    R = []
    for z, y, w in ((0.90, 0.62, 0.36), (1.02, 0.52, 0.35), (1.14, 0.43, 0.30), (1.23, 0.37, 0.22)):
        R.append([V((w * math.sin(a), y - 0.20 * (1 - math.cos(a)), z - 0.05 * (1 - math.cos(a)))) for a in [math.radians(-80 + 160 * k / 14) for k in range(15)]])
    t.netz(R, "glas_getoent")
    t.zug(R[-1], 0.007, "kunststoff_schwarz", 6)
    # Tunnel aus Aluminium, Trittbretter, Heckklappe, Gepäckträger
    t.huelle([ring(y, 0.235, 0.30, zo, 7) for y, zo in ((-1.55, 0.545), (-1.2, 0.56), (0.35, 0.585))], "aluminium")
    for s in (-1, 1):
        t.klotz((s * 0.40, -0.35, 0.295), (0.30, 1.75, 0.022), "gitterrost", None, 0.004)
        t.zug(bezier([(s * 0.55, 0.55, 0.32), (s * 0.565, 0.2, 0.30), (s * 0.565, -1.0, 0.30), (s * 0.42, -1.28, 0.34), (s * 0.25, -1.32, 0.42)], 6), 0.017, "kunststoff_schwarz", 8)
        t.zug([(s * 0.21, -0.98, 0.56), (s * 0.21, -1.02, 0.64), (s * 0.21, -1.50, 0.64), (s * 0.21, -1.54, 0.55)], 0.013, "stahl_dunkel", 8)
    for y in (-1.06, -1.2, -1.34, -1.48):
        t.rohr((-0.21, y, 0.64), (0.21, y, 0.64), 0.010, 0.010, "stahl_dunkel", 8)
    t.klotz((0, -1.60, 0.40), (0.42, 0.018, 0.34), "gummi", Matrix.Rotation(math.radians(16), 3, 'X'), 0.004)
    t.klotz((0, -1.545, 0.60), (0.34, 0.05, 0.055), "leucht_rot", None, 0.012)
    # Sitzbank: vorn schmal, hinten Sozius-Stufe
    sitz = [(0.10, 0.10, 0.62, 0.90, 2.6), (0.0, 0.135, 0.60, 0.88, 2.8), (-0.2, 0.165, 0.58, 0.835, 3.0), (-0.5, 0.185, 0.57, 0.815, 3.2), (-0.74, 0.185, 0.57, 0.84, 3.2), (-0.92, 0.18, 0.57, 0.87, 3.2), (-1.02, 0.15, 0.58, 0.83, 2.8)]
    t.huelle(glatt(sitz)[::-1], lambda i, k: "polster" if 25 < 360 * k / n < 155 else "kunststoff_schwarz")
    t.zug(bezier([(-0.16, -0.99, 0.70), (-0.17, -1.06, 0.98), (0, -1.08, 1.10), (0.17, -1.06, 0.98), (0.16, -0.99, 0.70)], 8), 0.016, "stahl_dunkel", 10)
    t.klotz((0, -1.05, 1.0), (0.26, 0.06, 0.18), "polster", Matrix.Rotation(math.radians(-6), 3, 'X'), 0.025)
    # Lenksäule, Lenker, Griffe, Spiegel, Tacho
    t.rohr((0, 0.40, 0.90), (0, 0.14, 1.10), 0.022, 0.022, "stahl_dunkel", 12)
    t.zug(bezier([(-0.37, -0.02, 1.10), (-0.24, 0.06, 1.11), (-0.10, 0.14, 1.10), (0.10, 0.14, 1.10), (0.24, 0.06, 1.11), (0.37, -0.02, 1.10)], 6), 0.013, "stahl_dunkel", 10)
    for s in (-1, 1):
        t.rohr((s * 0.25, 0.055, 1.11), (s * 0.375, -0.022, 1.10), 0.019, 0.019, "gummi", 12)
        t.zug([(s * 0.23, 0.10, 1.105), (s * 0.29, 0.10, 1.10), (s * 0.37, 0.05, 1.09)], 0.006, "stahl_dunkel", 6)
        t.zug([(s * 0.30, 0.40, 1.02), (s * 0.42, 0.36, 1.10)], 0.008, "kunststoff_schwarz", 6)
        t.klotz((s * 0.47, 0.35, 1.13), (0.13, 0.035, 0.08), "kunststoff_schwarz", Matrix.Rotation(math.radians(12 * s), 3, 'Z'), 0.012)
        t.klotz((s * 0.467, 0.329, 1.13), (0.115, 0.004, 0.066), "chrom", Matrix.Rotation(math.radians(12 * s), 3, 'Z'), 0)
    t.klotz((0, 0.20, 1.10), (0.24, 0.10, 0.03), "polster", Matrix.Rotation(math.radians(30), 3, 'X'), 0.012)
    t.klotz((0, 0.335, 1.035), (0.20, 0.035, 0.09), "kunststoff_schwarz", Matrix.Rotation(math.radians(-28), 3, 'X'), 0.012)
    # Skier mit Federbeinen und Dreieckslenkern
    for s in (-1, 1):
        x = s * 0.50
        R = []
        for y, z, w in ((0.42, 0.055, 0.045), (0.55, 0.018, 0.065), (0.9, 0.014, 0.07), (1.3, 0.014, 0.07), (1.5, 0.05, 0.062), (1.62, 0.13, 0.05), (1.68, 0.22, 0.036)):
            R.append(ring(y, w, z, z + 0.022, 5, x, 16))
        t.huelle(R[::-1], "kunststoff_schwarz")
        t.zug(bezier([(x, 1.64, 0.20), (x, 1.56, 0.27), (x, 1.40, 0.20), (x, 1.24, 0.05)], 6), 0.012, "lack", 8)
        t.klotz((x, 0.98, 0.09), (0.05, 0.24, 0.12), "stahl_dunkel", None, 0.012)
        t.rohr((x, 0.98, 0.12), (x - s * 0.04, 0.93, 0.40), 0.022, 0.026, "stahl_dunkel", 12)
        for a, b in (((x, 0.98, 0.20), (s * 0.22, 0.66, 0.34)), ((x, 0.98, 0.20), (s * 0.22, 1.08, 0.34)), ((x - s * .03, 0.94, 0.36), (s * 0.24, 0.7, 0.48)), ((x - s * .03, 0.94, 0.36), (s * 0.24, 1.05, 0.48))):
            t.rohr(a, b, 0.014, 0.014, "lack", 8)
        a, b = V((x - s * 0.06, 0.93, 0.24)), V((s * 0.24, 0.86, 0.60))
        t.rohr(a, b, 0.018, 0.018, "chrom", 10)
        r = (b - a).normalized()
        o = r.orthogonal().normalized()
        w2 = r.cross(o)
        t.zug([a + r * (0.03 + 0.28 * k / 60) + (o * math.cos(k * .78) + w2 * math.sin(k * .78)) * 0.034 for k in range(61)], 0.006, "blech_gelb", 6)
        t.rohr((x, 1.0, 0.115), (x, 0.96, 0.115), 0.03, 0.03, "stahl_dunkel", 10)
    # Raupe: Band mit Stollen und Laufrollen
    def bahn(u): # geschlossener Zug in der y-z-Ebene
        p = [(-1.42, 0.17, 0.15), (0.34, 0.17, 0.15)]
        return p
    band = []
    for k in range(13):
        a = math.radians(90 + 180 * k / 12); band.append((-1.37 + 0.155 * math.cos(a), 0.19 + 0.155 * math.sin(a)))
    for y in (-1.0, -0.6, -0.2):
        band.append((y, 0.035))
    for k in range(13):
        a = math.radians(-90 + 180 * k / 12); band.append((0.28 + 0.13 * math.cos(a), 0.27 + 0.13 * math.sin(a)))
    band.append((-0.5, 0.375))
    pts = [V((0, y, z)) for y, z in band]
    pts.append(pts[0])
    for dx in (0,):
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            t.balken(a, b, 0.38, 0.016, "gummi", V((0, 0, 1)) if abs((b - a).normalized().z) < .95 else V((0, 1, 0)), 0)
    s = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = (b - a).length
        r = (b - a) / L
        nrm = V((0, r.z, -r.y))
        while s < L:
            c = a + r * s
            for j in range(3):
                t.balken(c + V(((j - 1) * 0.125 - 0.05, 0, 0)) + nrm * -0.02, c + V(((j - 1) * 0.125 + 0.05, 0, 0)) + nrm * -0.02, 0.014, 0.035, "gummi", nrm, 0)
            s += 0.072
        s -= L
    for y, z, r in ((-1.37, 0.19, 0.14), (-1.0, 0.11, 0.065), (-0.65, 0.11, 0.065), (-0.3, 0.11, 0.065), (0.02, 0.12, 0.065), (0.28, 0.27, 0.115)):
        for x in (-0.12, 0.12):
            t.drehen([(0, -0.012), (r, -0.012), (r, 0.012), (0, 0.012)], (x, y, z), "kunststoff_schwarz", 20, Matrix.Rotation(math.pi / 2, 3, 'Y'))
    for x in (-0.12, 0.12):
        t.balken((x, -1.2, 0.075), (x, 0.0, 0.075), 0.03, 0.04, "aluminium")
        t.balken((x, -0.9, 0.09), (x, -0.45, 0.38), 0.025, 0.03, "stahl_dunkel")
        t.balken((x, -0.25, 0.09), (x, 0.1, 0.38), 0.025, 0.03, "stahl_dunkel")
    t.zug(bezier([(0.30, 0.8, 0.30), (0.42, 0.62, 0.24), (0.44, 0.5, 0.20)], 6), 0.028, "stahl_dunkel", 12)


KETTE = []


def raupe():
    t = Modell("pistenraupe")
    glatt = lambda st, k=4: [ring(*[a + (b - a) * (f / k) for a, b in zip(st[i], st[i + 1])]) for i in range(len(st) - 1) for f in range(k)] + [ring(*st[-1])]
    # Rahmen und Aufbau
    t.klotz((0, 0.1, 0.78), (1.5, 4.9, 0.46), "blech_anthrazit", None, 0.04)
    t.huelle(glatt([(-2.35, 1.02, 0.98, 1.28, 6), (-2.1, 1.06, 0.96, 1.34, 6), (0.2, 1.06, 0.96, 1.36, 6)])[::-1], "blech_rot") # Pritsche
    t.klotz((0, -1.15, 1.385), (1.98, 2.15, 0.03), "gitterrost", None, 0)
    for s in (-1, 1): # Bordwände und Ladung
        t.klotz((s * 1.02, -1.15, 1.52), (0.05, 2.2, 0.28), "blech_rot", None, 0.012)
        t.klotz((s * 1.36, 0.2, 1.33), (0.68, 4.6, 0.05), "blech_anthrazit", None, 0.015) # Kettenabdeckung
        t.balken((s * 1.69, -2.1, 1.30), (s * 1.69, 2.5, 1.30), 0.03, 0.12, "blech_rot")
        for q in range(4):
            t.balken((s * 1.05, -1.8 + q * 1.25, 1.1), (s * 1.6, -1.8 + q * 1.25, 1.3), 0.06, 0.05, "blech_anthrazit")
    t.klotz((0, -2.26, 1.52), (2.08, 0.05, 0.28), "blech_rot", None, 0.012)
    # Motorraum hinter der Kabine mit Gittern und Auspuff
    t.huelle(glatt([(-0.10, 0.93, 1.36, 2.02, 7), (0.05, 0.97, 1.36, 2.12, 7), (0.72, 0.97, 1.36, 2.18, 7)])[::-1], "blech_rot")
    for s in (-1, 1):
        for k in range(8):
            t.klotz((s * 0.975, 0.33, 1.55 + k * 0.065), (0.02, 0.46, 0.022), "kunststoff_schwarz", Matrix.Rotation(math.radians(25 * s), 3, 'Y'), 0.002)
    for k in range(9):
        t.klotz((-0.4 + k * 0.1, -0.105, 1.72), (0.03, 0.02, 0.42), "kunststoff_schwarz", None, 0.003)
    t.zug(bezier([(0.72, 0.2, 2.1), (0.72, 0.2, 2.55), (0.72, 0.17, 2.82), (0.72, 0.04, 2.95)], 6), 0.055, "chrom", 16)
    t.rohr((0.72, 0.2, 2.15), (0.72, 0.2, 2.6), 0.08, 0.08, "stahl_dunkel", 16)
    # Kabine: nach vorn geneigte Scheiben, Säulen, Dach
    def kab(z): # Umriss (halbe Breite, hinten, vorn) auf Höhe z
        f = (z - 1.36) / 1.55
        return 1.02 - 0.10 * max(0, f - .4), 0.76, 2.30 + 0.30 * min(1, f * 1.6) - 0.34 * max(0, f - .62) / .38
    def ecke(z, sx, vorn, r=0.0):
        w, h, v = kab(z)
        return V((sx * (w - r), v if vorn else h, z))
    zs = [1.36, 1.55, 1.78, 2.1, 2.4, 2.65, 2.86]
    def streifen(f, mats): # Reihe von Feldern nach oben
        for i in range(len(zs) - 1):
            a, b = f(zs[i])
            c, d = f(zs[i + 1])
            t.flaeche([a, b, d, c], mats[i], None, True)
    unten = ["blech_rot", "blech_rot"] + ["glas"] * 4
    streifen(lambda z: (ecke(z, 1, False), ecke(z, 1, True)), unten)
    streifen(lambda z: (ecke(z, -1, True), ecke(z, -1, False)), unten)
    streifen(lambda z: (ecke(z, 1, True), ecke(z, -1, True)), ["blech_rot"] + ["glas"] * 5)
    streifen(lambda z: (ecke(z, -1, False), ecke(z, 1, False)), ["blech_anthrazit"] * 3 + ["glas"] * 3)
    for sx in (-1, 1):
        for vorn in (False, True):
            t.zug([ecke(z, sx, vorn, .015) for z in zs], 0.042, "blech_anthrazit", 10)
        t.zug([V((sx * (kab(z)[0] + .004), 1.32, z)) for z in zs], 0.03, "blech_anthrazit", 8)
        t.zug([ecke(1.80, sx, False), ecke(1.80, sx, True)], 0.022, "kunststoff_schwarz", 8)
        t.zug([V((sx * 1.05, 1.42, 1.62)), V((sx * 1.08, 1.45, 1.62)), V((sx * 1.08, 1.60, 1.62)), V((sx * 1.05, 1.63, 1.62))], 0.013, "chrom", 8)
        # Spiegel, Tritte
        t.zug(bezier([ecke(2.3, sx, True), V((sx * 1.32, 2.62, 2.36)), V((sx * 1.40, 2.62, 2.22))], 5), 0.016, "kunststoff_schwarz", 8)
        t.klotz((sx * 1.42, 2.60, 2.08), (0.22, 0.07, 0.36), "kunststoff_schwarz", Matrix.Rotation(math.radians(8 * sx), 3, 'Z'), 0.025)
        t.klotz((sx * 1.42, 2.56, 2.08), (0.18, 0.004, 0.31), "chrom", Matrix.Rotation(math.radians(8 * sx), 3, 'Z'), 0)
        for k in range(2):
            t.klotz((sx * (1.45 - .18 * k), 1.55, 1.40 + 0.0 * k), (0.28, 0.5, 0.03), "gitterrost", None, 0.004)
    t.zug([ecke(1.52, -1, True), ecke(1.52, 1, True)], 0.03, "blech_anthrazit", 8)
    t.klotz((0, 1.60, 2.93), (2.02, 1.86, 0.13), "blech_rot", Matrix.Rotation(math.radians(-1.5), 3, 'X'), 0.05)
    # Dach: Lichtbalken vorn und hinten, Rundumleuchte, Antenne
    for y, sg in ((2.48, 1), (0.72, -1)):
        t.klotz((0, y, 3.03), (1.7, 0.07, 0.05), "blech_anthrazit", None, 0.01)
        for k in range(6 if sg > 0 else 4):
            x = (k - (2.5 if sg > 0 else 1.5)) * 0.31
            t.klotz((x, y + 0.02 * sg, 3.10), (0.2, 0.12, 0.13), "kunststoff_schwarz", None, 0.02)
            t.klotz((x, y + 0.085 * sg, 3.10), (0.17, 0.012, 0.10), "leucht_weiss" if sg > 0 else "scheinwerfer", None, 0.004)
    for s in (-1, 1):
        t.drehen([(0.07, 0), (0.07, 0.04), (0.055, 0.05), (0.055, 0.15), (0.04, 0.18), (0, 0.18)], (s * 0.82, 1.2, 2.99), "glas_orange", 18)
        t.drehen([(0.02, 0.03), (0.02, 0.13), (0, 0.13)], (s * 0.82, 1.2, 2.99), "glut", 10)
        t.klotz((s * 0.72, 2.63, 1.44), (0.34, 0.05, 0.15), "kunststoff_schwarz", None, 0.02)
        for k in (-1, 1):
            t.klotz((s * 0.72 + k * 0.08, 2.66, 1.44), (0.13, 0.012, 0.11), "leucht_weiss", None, 0.01)
    t.rohr((-0.9, 0.85, 2.98), (-0.9, 0.80, 4.0), 0.008, 0.004, "kunststoff_schwarz", 6)
    # Innenraum
    for s in (-0.42, 0.42):
        t.klotz((s, 1.25, 1.74), (0.52, 0.52, 0.14), "polster", None, 0.05)
        t.klotz((s, 1.02, 2.10), (0.50, 0.13, 0.66), "polster", Matrix.Rotation(math.radians(8), 3, 'X'), 0.05)
        t.klotz((s, 0.97, 2.50), (0.28, 0.09, 0.18), "polster", None, 0.04)
        t.klotz((s, 1.2, 1.52), (0.36, 0.4, 0.3), "kunststoff_schwarz", None, 0.03)
    t.klotz((0, 2.13, 1.80), (1.7, 0.26, 0.22), "kunststoff_schwarz", Matrix.Rotation(math.radians(24), 3, 'X'), 0.05)
    t.flaeche([(-0.62, 2.03, 1.93), (-0.22, 2.03, 1.93), (-0.22, 2.12, 2.16), (-0.62, 2.12, 2.16)], "bild_monitor", [(0, 0), (1, 0), (1, 1), (0, 1)])
    for s in (-0.60, -0.24):
        t.rohr((s, 1.98, 1.7), (s, 1.72, 2.02), 0.014, 0.014, "stahl_dunkel", 8)
        t.drehen([(0, -0.03), (0.032, -0.02), (0.032, 0.03), (0, 0.045)], (s, 1.71, 2.03), "gummi", 12)
    # Ketten: Räder, Gurte; die Stege setzt Godot beweglich ein (kettensteg, kette.json)
    yh, yv, zu = -2.05, 2.25, 0.0
    def umlauf(d): # Punkte des Kettenumlaufs, d = Abstand der Gurtmitte
        P = []
        for k in range(17):
            a = math.radians(-90 - 180 * k / 16); P.append((yh + (0.44 + d) * math.cos(a), 0.62 + (0.44 + d) * math.sin(a) * 1.0))
        for y in (-1.0, 0.0, 1.0):
            P.append((y, 1.06 + d - 0.05 * math.sin(math.pi * (y - yh) / (yv - yh))))
        for k in range(17):
            a = math.radians(90 - 180 * k / 16); P.append((yv + (0.40 + d) * math.cos(a), 0.66 + (0.40 + d) * math.sin(a)))
        P += [(1.7, 0.09 - d), (0.8, 0.07 - d), (-0.2, 0.07 - d), (-1.2, 0.09 - d)]
        return P
    if not KETTE:
        KETTE.extend(umlauf(0.03))
    for s in (-1, 1):
        for y, z, r in ((yh, 0.62, 0.42), (yv, 0.66, 0.38), (-1.25, 0.44, 0.34), (-0.42, 0.44, 0.34), (0.42, 0.44, 0.34), (1.25, 0.44, 0.34)):
            t.drehen([(0.10, -0.12), (r * .62, -0.12), (r - .05, -0.10), (r, -0.06), (r, 0.06), (r - .05, 0.10), (r * .62, 0.12), (0.10, 0.12)], (s * 1.22, y, z), "gummi", 26, Matrix.Rotation(math.pi / 2, 3, 'Y'), False)
            t.drehen([(0, -0.105), (r * .64, -0.125), (r * .66, -.10), (r * .66, .10), (r * .64, 0.125), (0, 0.105)], (s * 1.22, y, z), "blech_rot", 26, Matrix.Rotation(math.pi / 2, 3, 'Y'))
            t.schrauben([(s * 1.345, y + r * .4 * math.cos(w), z + r * .4 * math.sin(w)) for w in [math.pi * i / 4 for i in range(8)]], .018, .02, "stahl_zink", (s, 0, 0))
            t.rohr((s * 0.72, y, z), (s * 1.22, y, z), 0.06, 0.06, "stahl_dunkel", 12)
        P = umlauf(0.0)
        for x in (0.98, 1.22, 1.48):
            t.zug([V((s * x, y, z)) for y, z in P], 0.075, "gummi", 8, kreis=True, flach=0.22)
    # Räumschild: gewölbt, mit Flügeln und Zähnen, Hubarme und Zylinder
    schild = []
    for k in range(9):
        f = k / 8
        schild.append((3.42 + 0.26 * math.sin(math.pi * f) * -1 + 0.12 * f, 0.10 + 1.02 * f))
    R = [[V((x, y + (abs(x) - 1.7) * 0.42 * (abs(x) > 1.7), z)) for x in (-2.55, -1.72, -1.7, -0.8, 0, 0.8, 1.7, 1.72, 2.55)] for y, z in schild]
    t.netz(R, "blech_anthrazit")
    t.netz([[p + V((0, -0.05, 0)) for p in r][::-1] for r in R], "blech_rot")
    t.zug([p + V((0, -0.025, 0)) for p in R[-1]], 0.045, "blech_rot", 10)
    t.zug([p + V((0, -0.02, 0)) for p in R[0]], 0.035, "stahl_dunkel", 8)
    for sx in (0, -1):
        t.zug([r[sx] + V((0, -0.025, 0)) for r in R], 0.04, "blech_rot", 8)
    for k in range(41):
        x = -2.5 + k * 0.125
        t.klotz((x, 3.44 + (abs(x) - 1.7) * 0.42 * (abs(x) > 1.7), 0.075), (0.07, 0.03, 0.13), "stahl_zink", None, 0.004)
    for s in (-1, 1):
        t.balken((s * 0.62, 2.3, 0.62), (s * 0.62, 3.30, 0.45), 0.14, 0.18, "blech_rot", fase=0.015)
        t.rohr((s * 0.3, 2.35, 1.12), (s * 0.45, 2.95, 0.84), 0.055, 0.055, "blech_rot", 14)
        t.rohr((s * 0.45, 2.95, 0.84), (s * 0.55, 3.3, 0.66), 0.03, 0.03, "chrom", 12)
        t.zug(bezier([(s * 0.2, 2.45, 1.0), (s * 0.15, 2.7, 1.12), (s * 0.4, 3.0, 0.95)], 6), 0.018, "gummi", 8)
    t.klotz((0, 3.28, 0.5), (1.5, 0.14, 0.24), "blech_rot", None, 0.02)
    # Heckfräse: Fräswelle, Abdeckung und Glättebrett mit Kammzähnen
    t.balken((-0.55, -2.2, 0.75), (-0.75, -3.15, 0.62), 0.12, 0.14, "blech_rot")
    t.balken((0.55, -2.2, 0.75), (0.75, -3.15, 0.62), 0.12, 0.14, "blech_rot")
    t.rohr((0, -2.3, 1.12), (0, -2.85, 0.85), 0.05, 0.05, "blech_rot", 14)
    t.rohr((0, -2.85, 0.85), (0, -3.1, 0.72), 0.028, 0.028, "chrom", 12)
    for s in (-1, 1):
        P = [[V((x, -3.05 - 0.36 * math.sin(a) - .02, 0.24 + 0.36 * math.cos(a) * 1.0)) for x in (s * 0.04, s * 2.15)][::s] for a in [math.radians(-70 + 150 * k / 10) for k in range(11)]]
        t.netz(P, "blech_anthrazit")
        t.netz([[p + V((0, 0.0, -0.03)) for p in r][::-1] for r in P], "blech_anthrazit")
        t.rohr((s * 0.06, -3.07, 0.22), (s * 2.12, -3.07, 0.22), 0.13, 0.13, "stahl_dunkel", 18)
        for k in range(34):
            for q in range(2):
                a = k * 0.9 + q * math.pi
                c = V((s * (0.12 + k * 0.06), -3.07, 0.22))
                t.balken(c, c + V((0, math.cos(a), math.sin(a))) * 0.21, 0.03, 0.02, "stahl_zink", fase=0)
        t.klotz((s * 1.1, -3.1, 0.62), (2.1, 0.16, 0.12), "blech_rot", None, 0.02)
        t.netz([[V((x, -3.42 - 0.30 * f, 0.20 - 0.17 * math.sin(f * 1.57))) for x in (s * 0.03, s * 2.2)][::s] for f in (0, .25, .5, .75, 1)], "kunststoff_schwarz")
        t.netz([[V((x, -3.42 - 0.30 * f, 0.185 - 0.17 * math.sin(f * 1.57))) for x in (s * 0.03, s * 2.2)][::-s] for f in (0, .25, .5, .75, 1)], "kunststoff_schwarz")
        for k in range(44):
            t.klotz((s * (0.06 + k * 0.049), -3.80, 0.022), (0.022, 0.2, 0.026), "kunststoff_schwarz", None, 0)
        t.klotz((s * 2.17, -3.15, 0.36), (0.03, 0.7, 0.5), "blech_rot", None, 0.01)
    # Schneereste auf Bühne und Abdeckung
    for x, y, w, l, h in ((-0.5, -1.7, 0.4, 0.5, 0.24), (0.35, -0.6, 0.5, 0.35, 0.18), (-1.38, -0.6, 0.28, 1.1, 0.11), (1.38, 0.9, 0.26, 0.8, 0.10), (1.4, -1.6, 0.24, 0.5, 0.12)):
        z = 1.40 if abs(x) < 1 else 1.355
        t.huelle([ring(y + l * q, max(.02, w * math.sqrt(1 - q * q)), z - .06, z + h * math.sqrt(max(.02, 1 - q * q)), 2.2, x, 16) for q in (.98, .8, .5, 0, -.5, -.8, -.98)][::-1], "schnee_dach")
    # Steg der Kette (Mitte = Gurt, oben = außen)
    g = Modell("kettensteg")
    g.platte([(-0.05, 0), (0.05, 0), (0.028, 0.02), (0.012, 0.085), (-0.012, 0.085), (-0.028, 0.02)], 1.22, "aluminium", Matrix.Translation((-0.61, 0, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), 0)
    for x in (-0.37, -0.13, 0.13, 0.38):
        g.klotz((x, 0, -0.01), (0.05, 0.10, 0.05), "stahl_dunkel", None, 0)


def kanonen():
    t = Modell("kanone")
    # Fahrgestell mit drei Stützen, Rad und Deichsel
    for w in (90, 210, 330):
        a = math.radians(w)
        c = V((math.cos(a), math.sin(a), 0))
        t.balken(V((0, 0, 0.62)), c * 1.05 + V((0, 0, 0.42)), 0.09, 0.09, "blech_blau", fase=0.008)
        t.rohr(c * 1.05 + V((0, 0, 0.62)), c * 1.05 + V((0, 0, 0.05)), 0.035, 0.035, "stahl_zink", 12)
        t.drehen([(0, 0), (0.15, 0), (0.13, 0.04), (0, 0.05)], c * 1.05 + V((0, 0, -0.01)), "stahl_dunkel", 18)
        t.zug([c * 1.05 + V((0, 0, 0.62)), c * 1.05 + V((0, 0, 0.72)), c * 1.05 + V((0.12, 0, 0.72))], 0.012, "stahl_dunkel", 8)
    for s in (-1, 1):
        t.drehen([(0.12, -0.09), (0.24, -0.09), (0.28, -0.05), (0.28, 0.05), (0.24, 0.09), (0.12, 0.09)], (s * 0.62, -0.05, 0.28), "gummi", 24, Matrix.Rotation(math.pi / 2, 3, 'Y'), False)
        t.drehen([(0, -0.05), (0.15, -0.07), (0.15, 0.07), (0, 0.05)], (s * 0.62, -0.05, 0.28), "blech_weiss", 20, Matrix.Rotation(math.pi / 2, 3, 'Y'))
    t.rohr((-0.6, -0.05, 0.28), (0.6, -0.05, 0.28), 0.03, 0.03, "stahl_dunkel", 10)
    t.rohr((0, 0, 0.45), (0, 0, 1.35), 0.09, 0.075, "blech_blau", 20)
    t.klotz((0.0, -0.42, 0.98), (0.46, 0.30, 0.62), "blech_grau", None, 0.03) # Schaltschrank
    t.klotz((0.0, -0.578, 1.10), (0.30, 0.012, 0.18), "glas_dunkel", None, 0.003)
    for k, m in enumerate(("leucht_gruen", "blech_gelb", "leucht_rot")):
        t.drehen([(0, 0), (0.022, 0), (0.018, 0.02), (0, 0.022)], (-0.1 + k * 0.1, -0.575, 0.93), m, 12, Matrix.Rotation(math.pi / 2, 3, 'X'))
    # Schlauch und Kabel in den Schnee
    t.zug(bezier([(0.12, -0.3, 0.72), (0.4, -0.7, 0.35), (0.9, -1.1, 0.06), (1.9, -1.3, 0.03), (3.0, -1.1, 0.0), (3.6, -0.9, -0.12)], 8), 0.045, "matte_blau", 12)
    t.zug(bezier([(-0.15, -0.5, 0.68), (-0.35, -0.9, 0.2), (-0.8, -1.4, 0.03), (-2.0, -1.7, 0.02), (-3.0, -1.6, -0.1)], 8), 0.016, "gummi", 8)
    # Gabel
    for s in (-1, 1):
        t.zug(bezier([(0, 0, 1.33), (s * 0.35, 0, 1.38), (s * 0.60, 0, 1.55), (s * 0.60, 0, 1.92)], 6), 0.045, "blech_blau", 12)
    # Turbine, Drehpunkt in Achshöhe 1,92
    k = Modell("kanone_rohr")
    m = Matrix.Rotation(-math.pi / 2, 3, 'X')
    k.drehen([(0.47, -0.62), (0.53, -0.60), (0.55, -0.45), (0.50, -0.25), (0.47, 0.2), (0.43, 0.66), (0.445, 0.68), (0.445, 0.76), (0.40, 0.76), (0.40, 0.68), (0.43, 0.2), (0.46, -0.25), (0.47, -0.62)], (0, 0, 0), "blech_blau", 40, m, False)
    for z in (0.60, 0.68):
        for q in range(40):
            a = 2 * math.pi * q / 40
            c = V((math.cos(a) * 0.45, z, math.sin(a) * 0.45))
            k.rohr(c, c + V((math.cos(a) * 0.03, 0.035, math.sin(a) * 0.03)), 0.011, 0.007, "messing", 6)
    k.drehen([(0.445, 0.57), (0.47, 0.58), (0.47, 0.71), (0.445, 0.72)], (0, 0, 0), "stahl_zink", 40, m, False)
    k.drehen([(0, -0.35), (0.12, -0.33), (0.16, -0.2), (0.16, 0.25), (0.10, 0.42), (0, 0.46)], (0, 0, 0), "stahl_dunkel", 24, m)
    for q in range(6):
        a = 2 * math.pi * q / 6
        c = V((math.cos(a), 0, math.sin(a)))
        k.balken(c * 0.14 + V((0, 0.1, 0)), c * 0.44 + V((0, 0.1, 0)), 0.02, 0.22, "blech_blau", V((0, 1, 0)))
    for r in (0.1, 0.18, 0.26, 0.34, 0.42, 0.49): # Schutzgitter hinten
        k.zug([(r * math.cos(2 * math.pi * q / 32), -0.64, r * math.sin(2 * math.pi * q / 32)) for q in range(32)], 0.006, "stahl_zink", 6, kreis=True)
    for q in range(8):
        a = math.pi * q / 8
        k.rohr((0.5 * math.cos(a), -0.64, 0.5 * math.sin(a)), (-0.5 * math.cos(a), -0.64, -0.5 * math.sin(a)), 0.006, 0.006, "stahl_zink", 6)
    for s in (-1, 1):
        k.drehen([(0, 0), (0.09, 0), (0.09, 0.09), (0, 0.09)], (s * 0.52, 0, 0), "stahl_dunkel", 16, V((s, 0, 0)).to_track_quat('Z', 'Y').to_matrix())
    k.huelle([ring(y, 0.34 * f, 0.38, 0.55 + 0.05 * f, 2.3, 0, 18) for y, f in ((-0.5, .5), (-0.4, .9), (0, 1), (0.4, .85), (0.55, .45))], "schnee_dach")
    d = Modell("dreh_fluegel")
    for q in range(9):
        a = 2 * math.pi * q / 9
        c, o = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        d.netz([[c * r + o * (w * (.5 - .5 * j)) + V((0, -0.3 + tw * (j - 1) * .5, 0)) for j in (0, 1, 2)] for r, w, tw in ((0.13, 0.10, 0.12), (0.28, 0.15, 0.10), (0.44, 0.17, 0.06))], "kunststoff_schwarz")
        d.netz([[c * r + o * (w * (.5 - .5 * j)) + V((0, -0.302 + tw * (j - 1) * .5, 0)) for j in (2, 1, 0)] for r, w, tw in ((0.13, 0.10, 0.12), (0.28, 0.15, 0.10), (0.44, 0.17, 0.06))], "kunststoff_schwarz")
    # Schneilanze
    l = Modell("lanze")
    l.drehen([(0.0, -0.5), (0.35, -0.5), (0.33, 0.12), (0, 0.14)], (0, 0, 0), "beton", 18)
    l.rohr((0, 0, 0.1), (0, 0, 2.2), 0.06, 0.05, "stahl_zink", 14)
    l.rohr((0, -0.9, 1.0), (0, 3.4, 9.2), 0.045, 0.032, "aluminium", 14)
    l.balken((0, 0, 1.4), (0, 0.35, 3.3), 0.05, 0.05, "stahl_zink")
    l.drehen([(0.05, -0.1), (0.09, -0.06), (0.09, 0.12), (0.03, 0.2), (0, 0.2)], (0, 3.45, 9.3), "messing", 16, V((0, 4.3, 8.2)).to_track_quat('Z', 'Y').to_matrix())
    l.drehen([(0.12, 0.3), (0.16, 0.3), (0.16, 1.2), (0.12, 1.2)], (0.0, 0, 0), "matte_gelb", 18, None, False)
    l.zug(bezier([(0, -0.9, 1.0), (0.1, -1.2, 0.5), (0.5, -1.4, 0.05), (1.3, -1.3, 0.0), (1.8, -1.2, -0.1)], 8), 0.035, "matte_blau", 10)


if __name__ == "__main__":
    import json
    leer()
    schneemobil(); raupe(); kanonen()
    aus(sys.argv[1])
    json.dump([[round(a, 4) for a in p] for p in KETTE], open(sys.argv[1].replace("fahrzeuge.glb", "kette.json"), "w"))
