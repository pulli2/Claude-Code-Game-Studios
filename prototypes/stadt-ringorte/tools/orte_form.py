"""Grundformen der Orte an der Ringstraße in Weltmetern (x zu den Bergen, z nach Osten): Flächen und Geländeform.
Wird von stadt-probehaus/tools/strassennetz.py benutzt, damit Straßen, Gelände und Orte dieselben Höhen haben."""
import numpy as np
from shapely.geometry import Point, Polygon, box

# Mitte und Höhe des Aussichtshügels
HUEGEL = (2505.0, 735.0, 23.0)
RAST_Y, SKI_Y, BRUCH_Y = -.10, 61.9, .9

# Fläche mit eigenem Belag; Maschenweite des Geländes in m
FLAECHEN = {
    "aussicht": (Point(HUEGEL[0], HUEGEL[1]).buffer(50), 1.6),
    "dorf": (Polygon([(1968, 1545), (2212, 1545), (2222, 1690), (2222, 1772), (2150, 1790), (1975, 1790), (1962, 1700)]), 2.2),
    "steinbruch": (Polygon([(1750, 2676), (1972, 2676), (1996, 2760), (2004, 2880), (1984, 2950), (1940, 2976), (1800, 2978), (1748, 2940), (1732, 2860), (1734, 2760)]), 1.35),
    "raststaette": (Polygon([(1016, 2604.2), (1186, 2604.2), (1192, 2716), (1184, 2730), (1024, 2730), (1012, 2716)]), 2.2),
    "hof": (Polygon([(744, 2366), (1206, 2366), (1206, 2594), (700, 2594), (690, 2560), (690, 2366)]), 3.0),
    "skidorf": (box(2762, -890, 2822, -816), 1.6),
}


def stufe(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _wellen(x, z, l, k=0.0):
    """Ruhiges Auf und Ab zwischen -1 und 1, ohne Zufall."""
    return .5 * np.sin(x / l + 1.7 * np.sin(z / l / 1.6 + k)) + .5 * np.sin(z / l * 1.13 + 1.3 * np.sin(x / l / 1.9 + 2 * k + .6))


# --- Aussichtshügel ------------------------------------------------------------------------------------------------
def huegel(x, z, h):
    cx, cz, top = HUEGEL
    r, w = np.hypot(x - cx, z - cz), np.arctan2(z - cz, x - cx)
    q = r * (1 + (.045 * np.sin(3 * w + 1.0) + .035 * np.sin(5 * w + .4)) * stufe(40, 70, r))
    k = 1 - stufe(41, 114, q)
    rauh = (1.1 * _wellen(x, z, 9.0) + .5 * _wellen(x, z, 3.7, 1.0)) * stufe(.02, .3, k) * (1 - stufe(.75, .97, k))
    return h + (top - np.minimum(h, 6.0)) * k + rauh


# --- Steinbruch -------------------------------------------------------------------------------------------------------
SOHLE = Polygon([(1766, 2690), (1954, 2690), (1962, 2745), (1956, 2820), (1938, 2868), (1902, 2886), (1862, 2874), (1822, 2890), (1782, 2866), (1764, 2806), (1758, 2752)])
RAMPE = [((1944, 2712), 1.0), ((1962, 2752), 3.6), ((1967, 2800), 7.8), ((1961, 2842), 11.4), ((1950, 2868), 13.0), ((1934, 2884), 13.4)]  # Fahrweg zur ersten Stufe
WAND, STUFE_H, BERME = 3.4, 12.0, 11.5
TEICH = (1788.0, 2846.0, 16.0)


def _abstand(poly, x, z):
    import shapely
    p = shapely.points(np.c_[np.ravel(x), np.ravel(z)])
    d = shapely.distance(poly, p) - np.where(shapely.contains(poly, p), shapely.distance(poly.boundary, p), 0)
    return d.reshape(np.shape(x))


def bruch(x, z, h):
    d = _abstand(SOHLE, x, z)
    uneben = 1.5 * _wellen(x, z, 7.0) + .8 * _wellen(x, z, 2.9, 2.0) + .35 * np.sin(x * 2.1 + z * 1.3)
    e = d + uneben
    boden = BRUCH_Y + .16 * _wellen(x, z, 11.0) + .06 * _wellen(x, z, 3.1, 1.0)
    schnitt = np.array(boden)
    for i in range(6):
        a = i * (WAND + BERME)
        schnitt = schnitt + STUFE_H * np.clip((e - a) / WAND, 0, 1) + .10 * np.clip(e - a - WAND, 0, BERME)
    vorn = stufe(2676, 2700, z)                                  # zur Ringstraße hin läuft die Sohle auf das flache Land aus
    boden = np.where(h < boden, h + (boden - h) * stufe(0, 14, -d), boden)
    offen = boden * vorn + h * (1 - vorn)
    aus = np.where(d < 0, offen, np.minimum(h, schnitt))
    # Fahrweg: Kasten mit ebener Sohle entlang der Rampe
    best, hoch = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
    for (a, ha), (b, hb) in zip(RAMPE[:-1], RAMPE[1:]):
        a, b = np.array(a, float), np.array(b, float)
        r = b - a
        t = np.clip(((x - a[0]) * r[0] + (z - a[1]) * r[1]) / (r @ r), 0, 1)
        q = np.hypot(x - a[0] - t * r[0], z - a[1] - t * r[1])
        hoch = np.where(q < best, ha + (hb - ha) * t, hoch)
        best = np.minimum(best, q)
    k = 1 - stufe(4.6, 7.4, best)
    aus = aus * (1 - k) + hoch * k
    t = np.hypot(x - TEICH[0], (z - TEICH[1]) * 1.25) * (1 + .12 * _wellen(x, z, 6.0, 3.0))
    return aus - 2.3 * (1 - stufe(TEICH[2] - 7, TEICH[2] + 1.5, t)) * (d < 2)


# --- Dorf, Raststätte, Skidorf -------------------------------------------------------------------------------------------
KIRCHE = (2006.0, 1640.0)


def dorf(x, z, h):
    r = np.maximum(np.abs(x - KIRCHE[0]) - 19, 0) ** 2 + np.maximum(np.abs(z - KIRCHE[1]) - 13, 0) ** 2
    innen = stufe(1945, 1965, x) * (1 - stufe(2200, 2220, x)) * stufe(1575, 1590, z) * (1 - stufe(1780, 1804, z))
    return h + 1.5 * (1 - stufe(0, 11, np.sqrt(r))) + .16 * _wellen(x, z, 21.0) * innen


def rast(x, z, h):
    seite = np.maximum(np.abs(x - 1101) - 78, 0)
    d = np.maximum(z - 2712, 0) + seite * .9
    return np.where(z > 2600, np.minimum(h, RAST_Y + .55 * d + .25 * _wellen(x, z, 6.0) * np.clip(d / 4, 0, 1)), h)


def ski(x, z, h):
    r = np.hypot(np.maximum(np.abs(x - 2790) - 25, 0), np.maximum(np.abs(z + 850) - 32, 0))
    k = 1 - stufe(0, 16, r)
    return h * (1 - k) + SKI_Y * k


def formen(x, z, h):
    """Natürliche Höhe h an den Punkten (x, z) um die Orte ergänzt."""
    x, z, h = (np.asarray(q, float) for q in (x, z, h))
    aus = np.array(h)
    for f, (x0, z0, x1, z1) in ((huegel, (2380, 610, 2630, 862)), (bruch, (1690, 2660, 2050, 3020)), (dorf, (1930, 1550, 2240, 1810)), (rast, (980, 2600, 1230, 2800)), (ski, (2740, -910, 2840, -790))):
        k = (x > x0) & (x < x1) & (z > z0) & (z < z1)
        if k.any():
            aus[k] = f(x[k], z[k], aus[k])
    return aus


def huegelstrasse():
    """Eckpunkte der Straße, die sich von der Ringstraße einmal um den Hügel auf den Parkplatz windet."""
    cx, cz, _ = HUEGEL
    p = [(2386.5, 806.0), (2398.0, 805.0), (2410.0, 803.5)]
    for w in np.arange(134.0, -68.0, -5.0):
        r = np.interp(w, [-66, -52, -34, 90, 134], [37.5, 47, 56, 84, 100])
        p.append((cx + r * np.cos(np.radians(w)), cz + r * np.sin(np.radians(w))))
    return [(round(float(a), 2), round(float(b), 2)) for a, b in p]


if __name__ == "__main__":
    p = np.array(huegelstrasse())
    print(len(p), np.hypot(*np.diff(p, axis=0).T).sum())
    X, Z = np.meshgrid(np.arange(1720, 2020, 20.0), np.arange(2660, 2980, 16.0))
    print(np.round(bruch(X, Z, np.clip((Z - 2700) * .1 + np.maximum(Z - 2820, 0) * .35, 0, 200)), 0).astype(int))
