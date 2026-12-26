"""Straßenmöbel der Innenstadt für src/viertel.gd: Ampel, Marktdach, Haltestelle, Kiosk, Brunnen, Parkuhr, Briefkasten, Zeitungskasten, Pergola.
Dazu übernimmt das Skript fertige Kleinteile (Räder, Cafétische, Marktware) aus den Gebäuden von ../stadt-blaulicht und ../stadt-gewerbe.
python blender/viertel.py <ausgabe.glb> <ordner mit bank.glb, ladepark.glb, supermarkt.glb, tankstelle.glb, polizei.glb, krankenhaus.glb ...>
Maße in m, z oben, Front nach -y, UV in Metern, Materialnamen aus src/materials.gd und src/viertel_material.gd
"""
import math, os, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teil import TEILE, Teil

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
V = Vector
FONT = bpy.data.fonts.load(str(Path(__file__).parent / "schriften" / "BebasNeue.ttf"))


def dreh(t, profil, mat, mitte=(0, 0, 0), n=32, achse=None):
    """Drehkörper aus [Radius, Höhe]; achse kippt ihn."""
    m = Matrix.Translation(mitte) @ (V((0, 0, 1)).rotation_difference(V(achse)).to_matrix().to_4x4() if achse else Matrix())
    t.netz([[m @ V((r * math.cos(math.tau * j / n), r * math.sin(math.tau * j / n), z)) for j in range(n)] for r, z in profil], mat, zu=True)


def schrift(t, text, gross, wo, mat, tief=0.004, rz=0.0):
    c = bpy.data.curves.new("text", 'FONT')
    c.font, c.body, c.size, c.extrude, c.align_x, c.resolution_u = FONT, text, gross, tief, 'CENTER', 4
    o = bpy.data.objects.new("text", c)
    b = bmesh.new()
    b.from_mesh(o.to_mesh())
    t._rein(b, mat, Matrix.Translation(wo) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'), (1, 1, 1))


def ampelkopf(t, p, d, drei=True, s=1.0):
    """Signalgeber, d = Blickrichtung. Die Linsen tragen die Materialien ampel_rot, ampel_gelb, ampel_gruen."""
    d = V(d).normalized()
    x = V((0, 0, 1)).cross(d)
    m = Matrix((x, -d, V((0, 0, 1)))).transposed() # lokale -y-Achse zeigt nach d
    farben = ["ampel_gruen", "ampel_gelb", "ampel_rot"] if drei else ["ampel_geh", "ampel_steh"]
    h = 0.29 * s
    p = V(p)
    mitte = p + V((0, 0, h * len(farben) / 2))
    t.klotz(mitte, (0.30 * s, 0.17 * s, h * len(farben) + 0.02), "lack_ampel", m, 0.03 * s)
    for i, f in enumerate(farben):
        o = p + V((0, 0, h * (i + 0.5)))
        vorn = o + d * 0.086 * s
        r = 0.100 * s
        ringe = [[vorn + d * a + (x * math.cos(math.tau * j / 28) + V((0, 0, 1)) * math.sin(math.tau * j / 28)) * q for j in range(28)] for q, a in ((r, 0.0), (r * 0.8, 0.010 * s), (r * 0.45, 0.017 * s), (0.001, 0.020 * s))]
        t.netz(ringe[::-1], f, zu=True)
        schute = []
        for a in (0.0, 0.05, 0.11, 0.17): # Blende über der Linse
            schute.append([vorn + d * a * s + (x * math.cos(w) + V((0, 0, 1)) * math.sin(w)) * (r + 0.012 * s) for w in [math.radians(-28 + 236 * j / 22 - (a * 90 if j < 6 else 0) + (a * 90 if j > 16 else 0)) for j in range(23)]])
        t.netz(schute, "lack_ampel")
        t.netz([list(reversed(q)) for q in [[u - (u - (vorn + d * ((u - vorn).dot(d)))).normalized() * 0.004 for u in z] for z in schute]], "lack_ampel")


def ampel():
    """Ampelmast an der Ecke mit Ausleger über der Fahrbahn. Der Ausleger zeigt nach -x, die Signalgeber nach -y zum Verkehr."""
    t = Teil("ampel")
    dreh(t, [(0.001, 0.0), (0.15, 0.0), (0.15, 0.03), (0.11, 0.05), (0.095, 0.40), (0.085, 0.42), (0.082, 0.9), (0.062, 5.15), (0.066, 5.2), (0.030, 5.26), (0.001, 5.27)][::-1], "lack_ampel")
    bogen = [V((0, 0, 4.70)), V((-0.30, 0, 4.98)), V((-0.8, 0, 5.10)), V((-2.0, 0, 5.17)), V((-3.3, 0, 5.20))]
    for a, b, r, q in zip(bogen, bogen[1:], (0.055, 0.052, 0.048, 0.042), (0.052, 0.048, 0.042, 0.034)):
        t.rohr(a, b, r, q, "lack_ampel", 14)
    ampelkopf(t, (-3.15, -0.12, 4.68), (0, -1, 0))
    t.rohr((-3.15, 0, 5.18), (-3.15, -0.10, 5.10), 0.022, 0.022, "lack_ampel", 8)
    ampelkopf(t, (0, -0.19, 2.35), (0, -1, 0), s=0.9)
    t.klotz((0, -0.08, 2.75), (0.05, 0.10, 0.05), "lack_ampel")
    t.klotz((0, -0.11, 1.10), (0.10, 0.07, 0.16), "handlauf_gelb", None, 0.012) # Anforderungstaster
    dreh(t, [(0.024, 0), (0.022, 0.012), (0.001, 0.014)][::-1], "edelstahl", (0, -0.145, 1.09), 16, (0, -1, 0))
    t.klotz((-1.7, -0.005, 4.86), (1.25, 0.02, 0.26), "schild_strasse", None, 0.004)
    schrift(t, "DOWNTOWN", 0.20, (-1.7, -0.017, 4.795), "lack_weiss_matt", 0.002)


def fussampel():
    """Signal für Fußgänger, blickt nach -y."""
    t = Teil("fussampel")
    dreh(t, [(0.001, 0.0), (0.11, 0.0), (0.11, 0.025), (0.065, 0.04), (0.055, 2.75), (0.02, 2.79), (0.001, 2.80)][::-1], "lack_ampel", n=20)
    ampelkopf(t, (0, -0.16, 2.12), (0, -1, 0), False, 0.8)
    t.klotz((0, -0.07, 2.35), (0.04, 0.08, 0.04), "lack_ampel")
    t.klotz((0, -0.085, 1.08), (0.09, 0.06, 0.15), "handlauf_gelb", None, 0.012)


def marktdach():
    """Marktstand 3,2 x 2,2 m: Gestell aus Holz, gestreiftes Dach mit Volant, Theke mit schräger Auslage. Front -y."""
    t = Teil("marktdach")
    b, l, h0, h1 = 1.55, 1.05, 2.15, 2.62
    for x in (-b, b):
        t.klotz((x, -l, h0 / 2), (0.065, 0.065, h0), "laerche")
        t.klotz((x, l, h1 / 2), (0.065, 0.065, h1), "laerche")
        t.balken((x, -l - 0.35, h0 - 0.14), (x, l + 0.05, h1 - 0.02), 0.05, 0.07, "laerche")
        t.balken((x, -l + 0.03, 0.42), (x, l - 0.03, 0.42), 0.04, 0.06, "laerche")
    for y, z in ((-l, h0 - 0.05), (l, h1 - 0.05), (-0.05, 0.40)):
        t.balken((-b, y, z), (b, y, z), 0.045, 0.075, "laerche")
    n = 16
    dach = []
    for i in range(15):
        s = i / 12
        if i <= 12:
            y = l + 0.12 + (-2 * l - 0.55) * s
            z = h1 + 0.06 - (h1 - h0 + 0.12) * s
            haengt = 0.035 * math.sin(math.pi * min(s, 1))
            dach.append([V((-b - 0.12 + (2 * b + 0.24) * j / (n * 6), y, z - haengt - 0.012 * abs(math.sin(math.pi * j / 48)))) for j in range(n * 6 + 1)])
        else:
            k = i - 12
            y = l + 0.12 - 2 * l - 0.55
            dach.append([V((-b - 0.12 + (2 * b + 0.24) * j / (n * 6), y - 0.006 * k, h0 - 0.06 - k * (0.07 + 0.045 * abs(math.sin(math.pi * j / 6))))) for j in range(n * 6 + 1)])
    t.netz(dach, lambda i, j: "stoff_a" if (j // 6) % 2 else "stoff_b")
    # Theke: Bretterfront, schräge Auslage mit Leisten
    for i in range(6):
        t.klotz((0, -0.98, 0.10 + i * 0.105), (2 * b - 0.10, 0.022, 0.098), "laerche_hell")
    neig = math.atan2(0.24, 1.15)
    q = Matrix.Rotation(neig, 3, 'X')
    t.klotz((0, -0.44, 0.78), (2 * b - 0.06, 1.18, 0.03), "laerche_hell", q)
    t.klotz((0, -1.02, 0.70), (2 * b, 0.03, 0.12), "laerche")
    for x in (-0.78, 0.0, 0.78):
        t.klotz((x, -0.44, 0.83), (0.02, 1.16, 0.09), "laerche", q)
    t.klotz((0, 0.55, 0.80), (2 * b - 0.4, 0.42, 0.03), "laerche_hell")
    for x in (-1.2, 1.2):
        t.klotz((x, 0.55, 0.40), (0.05, 0.36, 0.78), "laerche")
    t.balken((-b, -l + 0.02, h0 - 0.30), (b, -l + 0.02, h0 - 0.30), 0.02, 0.02, "laerche")
    for x in (-0.95, 0.0, 0.95): # Glühlampen unter dem Dach
        t.rohr((x, -0.35, h0 + 0.12), (x, -0.35, h0 - 0.08), 0.004, 0.004, "gummi", 6)
        dreh(t, [(0.001, 0.0), (0.030, 0.018), (0.034, 0.045), (0.018, 0.085), (0.014, 0.10)], "birne_markt", (x, -0.35, h0 - 0.18), 14)


def haltestelle():
    """Wartehäuschen 4 x 1,5 m aus Stahl und Glas mit Bank, Plakat und Fahrplan. Offen nach -y."""
    t = Teil("haltestelle")
    for x in (-1.95, 0, 1.95):
        t.klotz((x, 0.62, 1.22), (0.07, 0.07, 2.44), "alu_anthrazit", None, 0.008)
        t.balken((x, 0.62, 2.42), (x, -0.78, 2.50), 0.06, 0.09, "alu_anthrazit")
    t.klotz((0, -0.06, 2.54), (4.3, 1.75, 0.07), "alu_anthrazit", None, 0.02)
    t.klotz((0, -0.95, 2.52), (4.3, 0.05, 0.16), "alu_anthrazit", None, 0.01)
    t.klotz((0, -0.06, 2.495), (3.9, 0.10, 0.02), "leuchtband")
    for x in (-0.975, 0.975):
        t.klotz((x, 0.62, 1.22), (1.84, 0.012, 1.95), "glas_klar", None, 0)
        for z in (0.24, 2.20):
            t.klotz((x, 0.62, z), (1.88, 0.03, 0.04), "alu_anthrazit")
    t.klotz((-1.95, 0.02, 1.22), (0.012, 1.10, 1.95), "glas_klar", None, 0)
    for x in (-1.2, 1.2):
        t.klotz((x, 0.36, 0.22), (0.06, 0.32, 0.44), "alu_anthrazit", None, 0.01)
    for i in range(5):
        t.klotz((0, 0.22 + i * 0.075, 0.46), (2.9, 0.062, 0.03), "laerche", None, 0.006)
    t.klotz((1.95, -0.05, 1.25), (0.12, 1.22, 1.85), "alu_anthrazit", None, 0.015)
    schrift(t, "BUS", 0.13, (0, -0.978, 2.475), "leuchtband")


def kiosk():
    """Kiosk, sechseckig, Ø 3 m: Holzlamellen, Verkaufsfenster nach -y, Kupferdach, Zeitungen und Getränke hinter der Theke."""
    t = Teil("kiosk")
    R = 1.55
    ecke = [V((R * math.cos(math.radians(60 * i)), R * math.sin(math.radians(60 * i)), 0)) for i in range(6)]
    t.netz([[e * 1.03 + V((0, 0, z)) for e in ecke] for z in (0.0, 0.16)], "granit", zu=True)
    t.netz([[e * k + V((0, 0, 0.16)) for e in ecke] for k in (1.03, 0.001)], "granit", zu=True)
    for i in range(6):
        a, b = ecke[i], ecke[(i + 1) % 6]
        d = (b - a).normalized()
        n = V((d.y, -d.x, 0))
        m = Matrix((d, -n, V((0, 0, 1)))).transposed()
        t.klotz(a * 0.99 + V((0, 0, 1.40)), (0.13, 0.13, 2.5), "lack_kiosk", Matrix.Rotation(math.radians(60 * i), 3, 'Z'), 0.012)
        mitte = (a + b) / 2
        offen = i in (3, 4, 5) # Front und die beiden Seiten daneben
        oben = 1.02 if offen else 2.55
        k = 0.20
        while k < oben:
            t.klotz(mitte + V((0, 0, k + 0.04)), (R - 0.10, 0.03, 0.074), "lack_kiosk", m, 0.004)
            k += 0.082
        if offen:
            t.klotz(mitte + n * 0.10 + V((0, 0, 1.08)), (R + 0.16, 0.42, 0.045), "eiche", m, 0.01)
            t.klotz(mitte + V((0, 0, 2.46)), (R - 0.10, 0.05, 0.22), "lack_kiosk", m, 0.006)
            t.klotz(mitte - n * 0.02 + V((0, 0, 2.33)), (R - 0.25, 0.04, 0.025), "leuchtband", m)
        else:
            for z in (0.9, 1.35, 1.8, 2.2): # Regale innen
                t.klotz(mitte - n * 0.20 + V((0, 0, z)), (R - 0.25, 0.26, 0.022), "eiche", m)
                x = -R / 2 + 0.22
                while x < R / 2 - 0.2:
                    w = random.uniform(0.05, 0.10)
                    h = random.uniform(0.16, 0.30)
                    f = random.choice(["lack_rot", "lack_ocker", "lack_petrol", "lack_weiss", "lack_salbei", "lack_blau", "papier"])
                    t.klotz(mitte - n * 0.17 + d * x + V((0, 0, z + 0.012 + h / 2)), (w, 0.14, h), f, m, 0.006)
                    x += w + 0.012
    for k, z in ((1.16, 2.62), (1.20, 2.70)):
        pass
    dach = [[e * k + V((0, 0, z)) for e in ecke] for k, z in ((1.02, 2.60), (1.26, 2.60), (1.27, 2.72), (0.80, 2.92), (0.40, 3.18), (0.10, 3.50), (0.001, 3.54))]
    t.netz(dach, "kupfer", zu=True)
    dreh(t, [(0.03, 0.0), (0.03, 0.18), (0.07, 0.24), (0.07, 0.30), (0.001, 0.38)][::-1], "messing_alt", (0, 0, 3.48), 16)
    schrift(t, "KIOSK", 0.17, (0, -R * 0.866 - 0.030, 2.395), "schriftgold", 0.006)


def brunnen():
    """Marktbrunnen: rundes Becken mit Stufe, Schaft, zwei Schalen. Wasserflächen als eigenes Material."""
    t = Teil("brunnen")
    dreh(t, [(2.95, 0.0), (2.95, 0.14), (2.92, 0.16), (2.45, 0.16)][::-1], "granit", n=64)
    dreh(t, [(2.42, 0.15), (2.36, 0.22), (2.30, 0.50), (2.36, 0.56), (2.42, 0.58), (2.42, 0.64), (2.38, 0.66), (2.05, 0.66), (2.02, 0.64), (2.02, 0.20), (0.3, 0.20)][::-1], "stein_hell", n=64)
    dreh(t, [(0.42, 0.18), (0.42, 0.45), (0.30, 0.55), (0.22, 0.75), (0.20, 1.10), (0.26, 1.28), (0.34, 1.36)][::-1], "stein_hell", n=32)
    dreh(t, [(0.20, 1.30), (0.60, 1.40), (0.98, 1.58), (1.10, 1.70), (1.10, 1.75), (1.04, 1.75), (0.94, 1.64), (0.20, 1.56)][::-1], "stein_hell", n=48)
    dreh(t, [(0.15, 1.52), (0.12, 1.85), (0.15, 2.10), (0.20, 2.16)][::-1], "stein_hell", n=24)
    dreh(t, [(0.12, 2.12), (0.36, 2.20), (0.55, 2.34), (0.55, 2.38), (0.50, 2.38), (0.42, 2.30), (0.08, 2.26)][::-1], "stein_hell", n=40)
    dreh(t, [(0.08, 2.24), (0.06, 2.42), (0.10, 2.50), (0.11, 2.58), (0.05, 2.68), (0.001, 2.70)][::-1], "stein_hell", n=20)
    for r, z in ((2.04, 0.54), (1.02, 1.71), (0.49, 2.35)):
        dreh(t, [(r, z), (0.001, z)][::-1], "brunnenwasser", n=48)


def parkuhr():
    t = Teil("parkuhr")
    t.klotz((0, 0, 0.62), (0.17, 0.14, 1.24), "lack_anthrazit", None, 0.012)
    t.klotz((0, -0.005, 1.42), (0.30, 0.20, 0.42), "lack_petrol", None, 0.03)
    t.klotz((0, -0.107, 1.50), (0.19, 0.008, 0.12), "schirm_dunkel", None, 0.003)
    for i in range(3):
        t.klotz((-0.06 + i * 0.06, -0.107, 1.36), (0.035, 0.010, 0.025), "edelstahl", None, 0.003)
    t.klotz((0, -0.107, 1.28), (0.16, 0.012, 0.04), "edelstahl", None, 0.003)
    t.klotz((0, 0.02, 1.72), (0.32, 0.22, 0.022), "solarzelle", Matrix.Rotation(-0.35, 3, 'X'), 0.004)
    t.rohr((0, 0.02, 1.6), (0, 0.02, 1.71), 0.02, 0.02, "lack_anthrazit", 10)
    schrift(t, "P", 0.22, (0, -0.073, 0.90), "lack_weiss")


def briefkasten():
    t = Teil("briefkasten")
    for x in (-0.16, 0.16):
        t.klotz((x, 0, 0.28), (0.045, 0.045, 0.56), "lack_anthrazit")
    t.klotz((0, 0, 0.92), (0.46, 0.36, 0.76), "lack_ocker", None, 0.035)
    t.klotz((0, -0.182, 1.16), (0.36, 0.018, 0.055), "lack_schwarz", None, 0.006)
    t.klotz((0, -0.195, 1.20), (0.38, 0.04, 0.018), "lack_ocker", None, 0.005)
    t.klotz((0, -0.183, 0.96), (0.26, 0.008, 0.16), "papier", None, 0.002)
    schrift(t, "SUNROCK POST", 0.075, (0, -0.186, 0.72), "lack_schwarz", 0.002)


def zeitung():
    """Zwei Zeitungskästen nebeneinander."""
    t = Teil("zeitung")
    for x, f in ((-0.27, "lack_rot"), (0.27, "lack_taube")):
        t.klotz((x, 0, 0.55), (0.48, 0.42, 0.86), f, None, 0.03)
        for e in (-0.18, 0.18):
            for y in (-0.15, 0.15):
                t.klotz((x + e, y, 0.06), (0.035, 0.035, 0.13), "lack_schwarz")
        t.klotz((x, -0.212, 0.76), (0.38, 0.010, 0.34), "schirm_dunkel", None, 0.004)
        t.klotz((x, -0.219, 0.74), (0.30, 0.004, 0.24), "papier", None, 0.001)
        schrift(t, "SUNROCK", 0.075, (x, -0.2225, 0.80), "lack_schwarz", 0.001)
        for i in range(4):
            t.klotz((x, -0.222, 0.775 - i * 0.028), (0.25 - 0.05 * (i % 2), 0.002, 0.010), "lack_grau", None, 0)
        t.klotz((x, -0.225, 0.52), (0.20, 0.030, 0.022), "edelstahl", None, 0.006)


def pergola():
    """Holzpergola 6 x 3 m mit Bank an der Rückseite."""
    t = Teil("pergola")
    for x in (-2.8, 0, 2.8):
        for y in (-1.25, 1.25):
            t.klotz((x, y, 1.25), (0.13, 0.13, 2.5), "laerche", None, 0.01)
            t.klotz((x, y, 0.06), (0.20, 0.20, 0.12), "lack_anthrazit", None, 0.01)
    for y in (-1.25, 1.25):
        t.klotz((0, y, 2.58), (6.5, 0.08, 0.18), "laerche", None, 0.008)
    for i in range(17):
        t.klotz((-3.0 + i * 0.375, 0, 2.73), (0.05, 3.3, 0.13), "laerche_hell", None, 0.006)
    for i in range(5):
        t.klotz((0, 0.82 + i * 0.09, 0.45), (5.2, 0.075, 0.035), "laerche_hell", None, 0.006)
    for x in (-2.2, -0.7, 0.7, 2.2):
        t.klotz((x, 1.0, 0.21), (0.07, 0.42, 0.43), "lack_anthrazit", None, 0.01)


def baumrost():
    """Kragen aus Cortenstahl um das Baumbeet im Parkstreifen, 2,2 x 1,9 m, mit Erde und Mulch."""
    t = Teil("beetrahmen")
    b, l = 1.10, 0.95
    for q, m in (((0, -l, 0.10), (2 * b, 0.05, 0.42)), ((0, l, 0.10), (2 * b, 0.05, 0.42)), ((-b, 0, 0.10), (0.05, 2 * l, 0.42)), ((b, 0, 0.10), (0.05, 2 * l, 0.42))):
        t.klotz(q, m, "corten", None, 0.008)
    n = 14
    t.netz([[V((-b + 0.02 + (2 * b - 0.04) * i / n, -l + 0.02 + (2 * l - 0.04) * j / n, 0.20 + 0.05 * math.sin(i * 1.3) * math.cos(j * 1.7) + 0.05 * math.exp(-((i - 7) ** 2 + (j - 7) ** 2) / 12))) for i in range(n + 1)] for j in range(n + 1)], "erde")


def podest():
    """Holzdeck eines Straßencafés im Parkstreifen, 5,2 x 2,0 m, mit Geländer und Pflanzkästen an drei Seiten. Gehweg bei +y."""
    t = Teil("podest")
    b, l, h = 2.55, 0.98, 0.13
    for i in range(14):
        t.klotz((0, -l + 0.07 + i * 0.14, h - 0.014), (2 * b, 0.132, 0.028), "laerche_hell", None, 0.004)
    t.klotz((0, -l + 0.01, 0.04), (2 * b, 0.03, 0.16), "laerche")
    for x in (-b, b):
        t.klotz((x, 0, 0.04), (0.03, 2 * l, 0.16), "laerche")
    def kasten(x0, y0, x1, y1):
        t.klotz(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.26), (x1 - x0, y1 - y0, 0.52), "corten", None, 0.01)
        t.klotz(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.525), (x1 - x0 - 0.06, y1 - y0 - 0.06, 0.02), "erde")
    for i in range(3):
        kasten(-b + 0.04 + i * 1.70, -l + 0.02, -b + 1.66 + i * 1.70, -l + 0.32)
    kasten(-b + 0.02, -l + 0.36, -b + 0.30, l - 0.30)
    kasten(b - 0.30, -l + 0.36, b - 0.02, l - 0.30)


for f in (ampel, fussampel, marktdach, haltestelle, kiosk, brunnen, parkuhr, briefkasten, zeitung, pergola, baumrost, podest):
    f()
for t in TEILE.values():
    o = t.fertig()
    print(t.name, sum(len(p.vertices) - 2 for p in o.data.polygons), t.mats)

NEHMEN = {
    "ladepark": ["bistrotisch", "schalenstuhl_sitz_senf", "schalenstuhl_sitz_tuerkis", "fahrrad_rad_gruen", "fahrrad_rad_weiss", "fahrrad_rad_rot", "fahrradbuegel", "kl_kuebel", "bau_sitzbank"],
    "tankstelle": ["schalenstuhl_sitz_koralle", "schalenstuhl_sitz_petrol"],
    "krankenhaus": ["fahrrad_rad_blau"],
    "polizei": ["fahrrad_rad_orange"],
    "supermarkt": ["aufsteller_sp_beeren", "aufsteller_sp_brot", "aufsteller_sp_ernte", "aufsteller_sp_saft", "kiste_kiste_gruen_60", "kiste_kiste_schwarz_60", "euro_palette", "tuete_steht",
                   "brot_laib", "brot_stange", "brot_kasten", "kaese_0", "kaese_1", "kaese_2", "kaese_3", "kaese_4", "muellcontainer_tonne_blau", "muellcontainer_tonne_gruen", "muellcontainer_tonne_schwarz"]
                  + ["obst_" + n for n in "apfel avocado banane birne granatapfel gurke kartoffel kiwi kohl lauch limette moehre orange paprika_gelb paprika_gruen paprika_rot rotkohl salat tomate zitrone zwiebel".split()],
}
quelle = Path(sys.argv[2])
for bau, namen in NEHMEN.items():
    vorher = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(quelle / (bau + ".glb")))
    neu = [o for o in bpy.data.objects if o not in vorher]
    for n in namen:
        o = next(q for q in neu if q.name.split(".")[0] == "muster_" + n and q.type == 'MESH')
        me = o.data.copy()
        k = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(k)
        k.matrix_world = o.matrix_world.copy()
        k.location = (0, 0, 0)
        for s in k.material_slots:
            roh = s.material.name.split(".")[0]
            s.material = bpy.data.materials.get(roh) or bpy.data.materials.new(roh)
        neu.remove(o)
        bpy.data.objects.remove(o)
        k.name = n
    for o in neu:
        bpy.data.objects.remove(o)
stoffe = {s.material.name for o in bpy.context.scene.objects if o.type == 'MESH' for s in o.material_slots}
print("STOFFE", " ".join(sorted(stoffe)))
for m in bpy.data.materials: # nur Namen, keine Bilder
    m.use_nodes = False
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True, export_apply=True, export_image_format='NONE')
