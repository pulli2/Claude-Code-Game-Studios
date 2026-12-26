"""Vierer-Sessellift: python3 blender/ski/lift.py assets/ski/lift.glb
Teile: sessel (Ursprung = Klemme am Seil, Fahrtrichtung +y), buegel (Drehpunkt an der Lehne), stuetze_kopf (Ursprung = Seilhöhe Mitte),
stuetze_schaft_<m>, station (Ursprung = Boden unter der Seilscheibe, Strecke nach +y), dreh_scheibe, kabine. Maße: SPUR, SEIL_H."""
import sys
from kit import *

SPUR, SEIL_H = 2.8, 4.15          # halber Abstand der Seile, Seilhöhe über dem Boden in den Stationen
SITZ, LEHNE = -3.60, -0.17        # Sitzfläche und Lehne unter bzw. hinter der Klemme


def sessel():
    t = Modell("sessel")
    # Klemme mit Federpaket, Führungsrolle
    t.klotz((0, 0, -0.05), (0.10, 0.36, 0.13), "stahl_zink", fase=0.015)
    t.rohr((0.05, -0.16, -0.02), (0.05, 0.16, -0.02), 0.045, 0.045, "stahl_dunkel", 14)
    t.drehen([(0.02, -0.03), (0.075, -0.03), (0.06, 0), (0.075, 0.03), (0.02, 0.03)], (0.13, 0, 0.02), "gummi", 18, Matrix.Rotation(math.pi / 2, 3, 'Y'))
    # Gehänge: Rohr schwingt hinter die Lehne und teilt sich in den Rahmen
    t.zug(bezier([(0, 0, -0.10), (0, 0.01, -0.7), (0, -0.05, -1.4), (0, -0.26, -2.0), (0, -0.36, -2.42)]), 0.042, "stahl_zink", 14)
    t.klotz((0, -0.36, -2.45), (0.34, 0.12, 0.13), "stahl_zink", fase=0.02)
    b = 1.06
    for s in (-1, 1):
        t.zug(bezier([(0.1 * s, -0.36, -2.45), (0.55 * s, -0.37, -2.47), (0.98 * s, -0.36, -2.56), (b * s, -0.34, -2.78), (b * s, -0.29, -3.2), (b * s, -0.24, SITZ - 0.02),
            (b * s, -0.12, SITZ - 0.11), (b * s, 0.2, SITZ - 0.09), (b * s, 0.40, SITZ - 0.07)], 8), 0.028, "stahl_zink", 12)
    for y, z in ((-0.30, -3.05), (-0.2, SITZ - 0.10), (0.36, SITZ - 0.08)):
        t.rohr((-b, y, z), (b, y, z), 0.022, 0.022, "stahl_zink", 10)
    # vier Sitze mit Mulde und Kopfstütze
    for i in range(4):
        x = (i - 1.5) * 0.51
        def polster(y0, y1, f, dick, mat, quer=0.235):
            R = []
            for k in range(9):
                u = k / 8
                q = math.sin(math.pi * u) ** 0.35 if 0 < u < 1 else 0.35
                c = f(u)
                n = (f(min(u + .01, 1)) - f(max(u - .01, 0))).normalized()
                o = V((0, -n.z, n.y))
                R.append([V((x + quer * math.copysign(abs(math.cos(a)) ** 0.45, math.cos(a)) * (0.9 + 0.1 * q), c.y, c.z)) + o * (dick * 0.5 * q * (math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a))) - (0.018 * (1 - abs(math.cos(a)) ** 2) if math.sin(a) > 0 else 0)) for a in [2 * math.pi * j / 20 for j in range(20)]])
            t.huelle([r[::-1] for r in R], mat)
        polster(0, 1, lambda u: V((0, -0.17 + 0.60 * u, SITZ - 0.035 + 0.035 * (2 * u - 1) ** 2 + 0.02 * u)), 0.085, "polster")
        polster(0, 1, lambda u: V((0, LEHNE - 0.03 - 0.085 * u, SITZ + 0.06 + 0.56 * u)), 0.075, "polster")
        t.klotz((x, LEHNE - 0.075, SITZ + 0.34), (0.40, 0.014, 0.44), "kunststoff_schwarz", Matrix.Rotation(math.radians(8.5), 3, 'X'), 0.006)
        t.klotz((x, 0.10, SITZ - 0.082), (0.40, 0.50, 0.014), "kunststoff_schwarz", None, 0.006)
    t.bild((0, -0.445, -2.45), 0.26, 0.10, "bild_sesselnummer")
    # Bügel: Drehpunkt oben an der Lehne, geschlossen gezeichnet
    b2 = Modell("buegel")
    for s in (-1, 1):
        b2.drehen([(0.02, -0.03), (0.05, -0.03), (0.05, 0.03), (0.02, 0.03)], (1.0 * s, 0, 0), "kunststoff_schwarz", 16, Matrix.Rotation(math.pi / 2, 3, 'Y'))
        b2.zug(bezier([(1.0 * s, 0, 0), (1.0 * s, 0.22, 0.02), (1.0 * s, 0.52, -0.12), (0.98 * s, 0.66, -0.34)], 8), 0.018, "stahl_zink", 10)
        b2.zug(bezier([(0.38 * s, 0.66, -0.34), (0.38 * s, 0.74, -0.6), (0.38 * s, 0.70, -0.95), (0.38 * s, 0.62, -1.06)], 8), 0.014, "stahl_zink", 8)
        b2.rohr((0.10 * s, 0.62, -1.06), (0.92 * s, 0.62, -1.06), 0.020, 0.020, "gummi", 10)
    b2.rohr((-0.99, 0.66, -0.34), (0.99, 0.66, -0.34), 0.026, 0.026, "gummi", 14)


def stuetze():
    t = Modell("stuetze_kopf")
    # Querjoch: Kastenträger, verjüngt; dazu Wartungsbühne, Rollenbatterien und Bergeöse
    for s in (-1, 1):
        a = [(0.0, -0.16), (0.0, 0.62), (SPUR + 0.25, 0.60), (SPUR + 0.25, 0.36)]
        t.platte([(s * x, z) for x, z in a], 0.24, "stahl_zink", Matrix.Translation((0, 0.12, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), 0.012)
        x = s * SPUR
        t.klotz((x, 0, 0.20), (0.05, 2.5, 0.16), "stahl_zink", fase=0.01)
        t.klotz((x, 0, 0.36), (0.22, 0.5, 0.18), "stahl_zink", fase=0.01)
        for k in range(8):
            y = (k - 3.5) * 0.335
            t.drehen([(0.03, -0.045), (0.155, -0.045), (0.165, -0.03), (0.135, -0.008), (0.135, 0.008), (0.165, 0.03), (0.155, 0.045), (0.03, 0.045)], (x + 0.0, y, -0.135), "rolle", 20, Matrix.Rotation(math.pi / 2, 3, 'Y'))
            t.rohr((x - 0.09, y, -0.135), (x + 0.10, y, -0.135), 0.022, 0.022, "stahl_dunkel", 8)
        for k in range(4):
            y = (k - 1.5) * 0.67
            for d in (-0.07, 0.07):
                t.balken((x + d, y - 0.2, -0.12), (x + d, y + 0.2, -0.12), 0.012, 0.07, "stahl_zink", V((1, 0, 0)), 0.002)
            t.balken((x, y, 0.12), (x, y, -0.05), 0.05, 0.03, "stahl_zink", V((1, 0, 0)), 0.003)
        # Bühne außen mit Geländer
        q = x + s * 0.62
        t.klotz((q, 0, -0.42), (0.55, 2.9, 0.03), "gitterrost", fase=0.0)
        for y in (-1.4, 0, 1.4):
            t.rohr((q + s * 0.26, y, -0.42), (q + s * 0.26, y, 0.62), 0.018, 0.018, "stahl_zink", 8)
        for z in (0.1, 0.62):
            t.rohr((q + s * 0.26, -1.4, z), (q + s * 0.26, 1.4, z), 0.016, 0.016, "stahl_zink", 8)
        t.balken((q, 0, -0.40), (x, 0, 0.30), 0.06, 0.02, "stahl_zink")
        # Bergehorn über dem Seil
        t.zug(bezier([(x, 0, 0.45), (x, 0, 1.15), (x - s * 0.12, 0, 1.35), (x - s * 0.55, 0, 1.38)], 6), 0.035, "stahl_zink", 10)
    t.klotz((0, 0, 0.18), (0.62, 0.52, 0.72), "stahl_zink", fase=0.02)
    t.bild((0, -0.275, -1.5), 0.62, 0.62, "bild_stuetze")
    # Schäfte: konisches Rohr, Flansche, Leiter mit Rückenschutz, Betonfuß; Länge in ganzen Metern
    for h in range(6, 21):
        t = Modell("stuetze_schaft_%d" % h)
        rf = lambda z: 0.40 - 0.14 * (z + h) / h
        n = max(2, round(h / 5))
        t.drehen([(rf(-h + h * k / n), -h + h * k / n) for k in range(n + 1)], (0, 0, 0), "stahl_zink", 28)
        for k in range(1, n):
            z = -h + h * k / n
            t.drehen([(rf(z), z - .05), (rf(z) + .09, z - .05), (rf(z) + .09, z + .05), (rf(z), z + .05)], (0, 0, 0), "stahl_zink", 28)
            t.schrauben([((rf(z) + .055) * math.cos(w), (rf(z) + .055) * math.sin(w), z + .05) for w in [math.pi * i / 6 for i in range(12)]], .02, .03, "stahl_dunkel")
        t.drehen([(0.95, -h - 1.6), (0.85, -h + 0.38), (0.80, -h + 0.42), (0, -h + 0.42)], (0, 0, 0), "beton", 28)
        t.drehen([(0.62, -h + 0.42), (0.62, -h + 0.48), (0.40, -h + 0.48)], (0, 0, 0), "stahl_zink", 28)
        t.schrauben([(.53 * math.cos(w), .53 * math.sin(w), -h + 0.48) for w in [math.pi * i / 6 for i in range(12)]], .025, .06, "stahl_dunkel")
        for s in (-1, 1): # Leiter an der Rückseite
            t.rohr((s * 0.21, 0.56, -h + 2.6), (s * 0.21, 0.44, 0.0), 0.018, 0.018, "stahl_zink", 8)
        for k in range(int((h - 2.7) / 0.3)):
            z = -h + 2.75 + k * 0.3
            y = 0.56 - 0.12 * (z + h - 2.6) / (h - 2.6)
            t.rohr((-0.21, y, z), (0.21, y, z), 0.013, 0.013, "stahl_zink", 6)
        for k in range(max(1, int((h - 5) / 1.4) + 1)):
            z = -h + 4.6 + k * 1.4
            y = 0.56 - 0.12 * (z + h - 2.6) / (h - 2.6)
            if z < -0.2:
                t.zug(bezier([(-0.21, y, z), (-0.36, y + 0.32, z), (0, y + 0.72, z), (0.36, y + 0.32, z), (0.21, y, z)], 6), 0.011, "stahl_zink", 6, False)
        # Prallmatte um den Fuß, blau mit gelbem Rand
        t.drehen([(0.56, -h + 0.45), (0.74, -h + 0.45), (0.76, -h + 0.55), (0.76, -h + 2.3), (0.72, -h + 2.42), (0.45, -h + 2.42)], (0, 0, 0), "matte_blau", 28)
        for z in (0.62, 2.12):
            t.drehen([(0.765, -h + z), (0.772, -h + z + 0.02), (0.772, -h + z + 0.16), (0.765, -h + z + 0.18)], (0, 0, 0), "matte_gelb", 28, None, False)


def station():
    t = Modell("station")
    H = SEIL_H
    y0, y1 = -4.3, 11.5
    # zwei Betonpfeiler mit Stahlkopf und Fundament
    for y in (0.0, 8.2):
        t.drehen([(0.0, -1.0), (1.5, -1.0), (1.5, 0.10), (1.45, 0.16), (0, 0.16)], (0, y, 0), "beton", 8, Matrix.Rotation(math.pi / 8, 3, 'Z'))
        R = [ring(0, 0.62 - 0.12 * k / 5, -0.85 + 0.1 * k / 5, 0.85 - 0.1 * k / 5, 5, 0, 28) for k in range(6)]
        z = [0.1, 0.9, 1.8, 2.7, 3.4, 4.0]
        t.huelle([[V((p.x, y + p.z, z[k])) for p in r][::-1] for k, r in enumerate(R)], "beton", hoch=True)
        t.klotz((0, y, 4.06), (1.5, 1.9, 0.12), "stahl_zink", fase=0.01)
        t.schrauben([(x, y + q, 4.12) for x in (-.65, .65) for q in (-.8, -.3, .3, .8)], .03, .05, "stahl_dunkel")
        for s in (-1, 1):
            t.balken((s * 0.5, y, 3.2), (s * 2.3, y, H + 0.62), 0.16, 0.16, "stahl_zink", fase=0.008)
    # Stahlrahmen, Schienen und Reifenförderer unter der Haube
    for s in (-1, 1):
        for x in (0.7, 2.3, 3.35):
            t.balken((s * x, y0 + 0.4, H + 0.72), (s * x, y1 - 0.2, H + 0.72), 0.12, 0.22, "stahl_zink", fase=0.006)
        t.rohr((s * (SPUR + 0.16), 0.0, H + 0.10), (s * (SPUR + 0.16), y1 - 0.4, H + 0.10), 0.03, 0.03, "stahl_dunkel", 8)
        for k in range(24):
            y = 0.5 + k * 0.44
            t.drehen([(0.05, -0.05), (0.17, -0.05), (0.19, -0.02), (0.19, 0.02), (0.17, 0.05), (0.05, 0.05)], (s * (SPUR - 0.05), y, H + 0.33), "gummi", 18, Matrix.Rotation(math.pi / 2, 3, 'Y'))
            t.drehen([(0.0, -0.055), (0.09, -0.055), (0.09, 0.055), (0, 0.055)], (s * (SPUR - 0.05), y, H + 0.33), "blech_gelb", 14, Matrix.Rotation(math.pi / 2, 3, 'Y'))
            t.rohr((s * (SPUR - 0.4), y, H + 0.33), (s * (SPUR + 0.1), y, H + 0.33), 0.022, 0.022, "stahl_dunkel", 6)
    for y in [y0 + 0.6 + k * 1.62 for k in range(10)]:
        t.balken((-3.35, y, H + 0.86), (3.35, y, H + 0.86), 0.10, 0.14, "stahl_zink", fase=0.005)
    # Bogenschiene hinten
    t.zug([((SPUR + 0.16) * math.cos(a), -(SPUR + 0.16) * math.sin(a), H + 0.10) for a in [math.pi * k / 24 for k in range(25)]], 0.03, "stahl_dunkel", 8)
    # Antrieb und Getriebe zwischen den Seilen
    t.klotz((0, 0.2, H + 0.62), (1.25, 1.6, 0.5), "blech_blau", fase=0.05)
    t.rohr((0, 1.2, H + 0.66), (0, 2.6, H + 0.66), 0.36, 0.36, "blech_blau", 24)
    for k in range(9):
        t.drehen([(0.36, 0), (0.40, 0), (0.40, 0.03), (0.36, 0.03)], (0, 1.35 + k * 0.13, H + 0.66), "blech_blau", 24, Matrix.Rotation(-math.pi / 2, 3, 'X'), False)
    t.klotz((0, 3.0, H + 0.66), (0.5, 0.36, 0.5), "stahl_dunkel", fase=0.03)
    # Haube: gewölbte Schale, hinten rund, vorn abgeschrägt, mit Lichtband und Streifen
    n = 34
    form = [(y0 - 0.15, 2.2, 5.15, 6.3), (y0 + 0.05, 2.9, 4.95, 6.75), (y0 + 0.7, 3.55, 4.86, 7.1), (y0 + 1.8, 3.92, 4.84, 7.32), (-0.8, 4.0, 4.84, 7.42), (4.0, 4.0, 4.84, 7.44), (8.6, 4.0, 4.84, 7.34), (y1 - 0.9, 3.95, 4.84, 7.18), (y1 - 0.1, 3.88, 4.88, 6.98), (y1 + 0.10, 3.80, 4.98, 6.86)]
    fein = []
    for i in range(len(form) - 1):
        for k in range(4):
            f = k / 4
            fein.append(tuple(a + (b - a) * f for a, b in zip(form[i], form[i + 1])))
    fein.append(form[-1])
    def farbe(i, k):
        w = 360 * (k + 0.5) / n
        seite = w < 20 or w > 340 or 160 < w < 200
        y = fein[min(i, len(fein) - 1)][0]
        if seite and -0.6 < y < 10.0:
            return "glas_dunkel" if (i % 4) else "blech_anthrazit"
        if 200 <= w <= 222 or 318 <= w <= 340:
            return "blech_rot"
        return "blech_grau" if 222 < w < 318 else "blech_weiss"
    t.huelle([ring(y, w, zu, zo, 3.4, 0, n) for y, w, zu, zo in fein], farbe)
    # Schnee auf der Haube
    t.huelle([ring(y, w * 0.80, zo - 0.45, zo + 0.16, 2.6, 0.12 * math.sin(y), 24) for y, w, zu, zo in fein[5:-4]], "schnee_dach")
    # Schriftzug an beiden Seiten und vorn
    for s in (-1, 1):
        t.flaeche([(s * 4.03, q, z) for q, z in (((1.6, 6.32), (7.6, 6.32), (7.6, 6.82), (1.6, 6.82)) if s > 0 else ((7.6, 6.32), (1.6, 6.32), (1.6, 6.82), (7.6, 6.82)))], "bild_lift_schrift", [(0, 0), (1, 0), (1, 1), (0, 1)])
    t.bild((0, y1 + 0.14, 5.92), 2.6, 0.62, "bild_lift_nummer", 180)
    # Leuchten unter der Haube
    for y in (-1.5, 2.5, 6.5, 10.0):
        for s in (-1, 1):
            t.klotz((s * 3.55, y, 4.80), (0.16, 1.2, 0.07), "leucht_weiss", fase=0.01)
    # Geländer seitlich am Umlauf (hinten offen für das Fangnetz)
    for s in (-1, 1):
        for q in range(5):
            y = 6.5 + q * 1.5
            t.rohr((s * 4.6, y, -0.3), (s * 4.6, y, 1.1), 0.024, 0.024, "stahl_zink", 8)
        for z in (0.55, 1.1):
            t.rohr((s * 4.6, 6.5, z), (s * 4.6, 12.5, z), 0.022, 0.022, "stahl_zink", 8)
    # Seilscheibe
    d = Modell("dreh_scheibe")
    R = SPUR
    d.drehen([(R - 0.24, -0.10), (R + 0.06, -0.10), (R + 0.09, -0.06), (R - 0.02, -0.03), (R - 0.02, 0.03), (R + 0.09, 0.06), (R + 0.06, 0.10), (R - 0.24, 0.10), (R - 0.24, -0.10)], (0, 0, H), "blech_gelb", 72, None, False)
    d.drehen([(0, -0.22), (0.42, -0.22), (0.42, 0.22), (0, 0.22)], (0, 0, H), "blech_gelb", 24)
    for k in range(8):
        w = math.pi * k / 4
        c = V((math.cos(w), math.sin(w), 0))
        d.balken(c * 0.35 + V((0, 0, H)), c * (R - 0.2) + V((0, 0, H)), 0.10, 0.16, "blech_gelb", fase=0.01)
    # Bedienkabine: gedämmter Container mit großen Fenstern, Pult, Stuhl und Uhr
    k = Modell("kabine")
    B, T, HH = 2.6, 3.0, 2.55
    k.klotz((0, 0, 0.05), (B + 0.5, T + 0.5, 0.30), "beton", fase=0.02)
    k.klotz((0, 0, 0.215), (B - 0.1, T - 0.1, 0.03), "gummiboden", fase=0)
    for x in (-1, 1):
        for y in (-1, 1):
            k.klotz((x * (B / 2 - 0.06), y * (T / 2 - 0.06), 0.2 + HH / 2), (0.12, 0.12, HH), "blech_anthrazit", fase=0.01)
    def wand(a, b, unten, tuer=False):
        a, b = V(a), V(b)
        L, r = (b - a).length, (b - a).normalized()
        m = (a + b) / 2
        gr = math.atan2(r.y, r.x)
        D = Matrix.Rotation(gr, 3, 'Z')
        if not tuer:
            k.klotz(m + V((0, 0, 0.2 + unten / 2)), (L, 0.08, unten), "blech_rot", D, 0.005)
        k.klotz(m + V((0, 0, 0.2 + HH - 0.15)), (L, 0.08, 0.3), "blech_rot", D, 0.005)
        z0 = 0.2 + (unten if not tuer else 0.0)
        k.klotz(m + V((0, 0, (z0 + 0.2 + HH - 0.3) / 2)), (L, 0.02, 0.2 + HH - 0.3 - z0), "glas", D, 0)
        for q in ((0.5,) if L > 2 else ()):
            k.klotz(a + r * L * q + V((0, 0, (z0 + 0.2 + HH - 0.3) / 2)), (0.05, 0.07, 0.2 + HH - 0.3 - z0), "blech_anthrazit", D, 0.004)
        if tuer:
            k.klotz(m + V((0, 0, 0.62)), (L - 0.1, 0.05, 0.8), "blech_rot", D, 0.006)
            k.zug([m + D @ V((L * 0.35, -0.07, 1.10)), m + D @ V((L * 0.35, -0.09, 1.13)), m + D @ V((L * 0.35, -0.09, 1.37)), m + D @ V((L * 0.35, -0.07, 1.40))], 0.012, "chrom", 8)
    e, f = B / 2 - 0.06, T / 2 - 0.06
    wand((-e, -f, 0), (e, -f, 0), 0.95)
    wand((e, -f, 0), (e, f, 0), 0.95)
    wand((e, f, 0), (-e, f, 0), 0.95)
    wand((-e, f, 0), (-e, 0.35, 0), 0.95)
    wand((-e, 0.35, 0), (-e, -0.55, 0), 0.0, True)
    wand((-e, -0.55, 0), (-e, -f, 0), 0.95)
    k.klotz((0, 0, 0.2 + HH + 0.05), (B + 0.35, T + 0.35, 0.12), "blech_anthrazit", fase=0.02)
    k.huelle([ring(y, (B / 2 + 0.12) * f1, 0.2 + HH + 0.08, 0.2 + HH + 0.12 + 0.27 * f1, 3.0, 0, 24) for y, f1 in ((-T / 2 - 0.1, 0.72), (-T / 2 + 0.05, 0.94), (-0.5, 1.0), (0.6, 0.97), (T / 2 - 0.05, 0.93), (T / 2 + 0.1, 0.7))], "schnee_dach")
    k.klotz((0.72, 0.1, 1.12), (0.62, 2.2, 0.05), "eiche", fase=0.006)
    k.klotz((0.88, 0.1, 0.66), (0.3, 2.1, 0.88), "blech_grau", fase=0.01)
    k.klotz((0.80, 0.35, 1.22), (0.42, 0.9, 0.18), "blech_grau", Matrix.Rotation(math.radians(-14), 3, 'Y'), 0.02)
    for i, (y, mat) in enumerate(((0.0, "leucht_rot"), (0.16, "leucht_gruen"), (0.32, "leucht_gruen"), (0.48, "blech_gelb"), (0.64, "blech_rot"))):
        k.drehen([(0, 0), (0.035, 0), (0.035, 0.03), (0.02, 0.04), (0, 0.04)], (0.77, y, 1.315), mat, 14, Matrix.Rotation(math.radians(-14), 3, 'Y'))
    k.klotz((0.9, -0.55, 1.36), (0.05, 0.56, 0.36), "kunststoff_schwarz", None, 0.01)
    k.flaeche([(0.87, -0.80, 1.21), (0.87, -0.30, 1.21), (0.87, -0.30, 1.51), (0.87, -0.80, 1.51)][::-1], "bild_monitor", [(0, 1), (1, 1), (1, 0), (0, 0)][::-1])
    k.drehen([(0, 0.2), (0.28, 0.2), (0.28, 0.24), (0.04, 0.28), (0.04, 0.62), (0, 0.62)], (0.05, 0.2, 0), "kunststoff_schwarz", 20)
    k.klotz((0.05, 0.2, 0.67), (0.46, 0.46, 0.09), "polster", None, 0.035)
    k.klotz((-0.19, 0.2, 1.02), (0.07, 0.42, 0.5), "polster", None, 0.03)
    k.klotz((-0.2, 0, 0.2 + HH - 0.02), (0.14, 1.2, 0.05), "leucht_weiss", None, 0.01)
    k.bild((0, -T / 2 - 0.0, 2.6), 1.9, 0.26, "bild_liftwart")


if __name__ == "__main__":
    leer()
    sessel(); stuetze(); station()
    aus(sys.argv[1])
