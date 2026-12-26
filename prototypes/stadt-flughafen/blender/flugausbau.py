"""Innenausbau des Terminals: Tragwerk, Bodeneinlagen, Holzwände, Pflanzinseln, Werbeträger, Technik und Kleinteile.
Wird von flughafen.py aufgerufen; Maße in Metern, y zeigt zum Vorfeld."""
import math
import random

import numpy as np
from flugkern import Netz, at, text

TAU, HALF = math.tau, math.pi / 2


def tragwerk(H, X, roof_z, sky):
    """Längsträger auf den Astenden der Baumstützen, darunter das Gelenk; Querlaschen an den Lamellen."""
    b = H.z("traeger")
    for y in (-11.4, -5.0, 6.8, 13.2, 31.3, 37.7):
        z = roof_z(y)
        b.rbox((0, y, z - .15), (2 * X + 9.4, .16, .05), "flug_weiss", .008)           # Untergurt
        b.rbox((0, y, z + .005), (2 * X + 9.4, .16, .05), "flug_weiss", .008)          # Obergurt
        b.rbox((0, y, z - .07), (2 * X + 9.4, .03, .15), "flug_weiss", .004)           # Steg
        for x in np.arange(-X - 4, X + 4.1, 3.0):                                       # Rippen und Schrauben
            b.rbox((x, y, z - .07), (.02, .14, .14), "flug_weiss", .002, 1)


def boden(H, X, UP, hole):
    """Dunkle Einlagen mit Messingfuge und ein Leitstreifen für Blinde."""
    f = H.z("einlagen")
    def band(x0, y0, x1, y1, z):
        f.flat([(x0, y0, z + .004), (x1, y0, z + .004), (x1, y1, z + .004), (x0, y1, z + .004)], "granit_dunkel", n=(0, 0, 1))
        if x1 - x0 > y1 - y0:
            for y in (y0, y1):
                f.rbox(((x0 + x1) / 2, y, z + .002), (x1 - x0, .012, .009), "messing_matt", .001, 1)
        else:
            for x in (x0, x1):
                f.rbox((x, (y0 + y1) / 2, z + .002), (.012, y1 - y0, .009), "messing_matt", .001, 1)
    band(-X + .3, 2.05, X - 10.5, 2.35, 0)
    band(-X + .3, 13.55, X - 10.5, 13.85, 0)
    for x in (-44, -22, 0, 22, 44):
        band(x - .15, 2.36, x + .15, 13.54, 0)
    band(-X + .3, 25.7, X - .3, 26.0, UP)
    band(-X + .3, 43.2, hole[0], 43.5, UP)
    band(hole[0], 43.2, X - .3, 43.5, UP)
    for x in (-44, -29, 25.6, 49.3):
        band(x - .15, 26.01, x + .15, 43.19, UP)
    L = [((2.6, 2.6), (2.6, 18.4)), ((2.9, 3.0), (36.0, 3.0))]
    for a, c in L:
        d = np.array(c, float) - np.array(a, float)
        n = np.linalg.norm(d)
        T = at(a[0], a[1], 0, math.atan2(d[1], d[0]))
        for k in range(5):
            f.add(Netz().rbox((n / 2, -.13 + k * .065, .003), (n, .022, .008), "rillen", .002, 1), T)


def holzwand(H, x, y0, y1, z0, z1, sx, fuge=1.2):
    """Eichenfurnier in Tafeln mit Schattenfuge, Sockel aus Stahl und Lichtvoute. sx: Richtung in den Raum."""
    b = H.z("holzwand")
    n = max(1, round((y1 - y0) / fuge))
    w = (y1 - y0) / n
    b.rbox((x - sx * .01, (y0 + y1) / 2, (z0 + z1) / 2), (.02, y1 - y0, z1 - z0), "flug_dunkel", .002, 1)
    for i in range(n):
        for a, c in ((z0 + .14, z0 + 2.42), (z0 + 2.44, z1 - .10)):
            b.rbox((x + sx * .02, y0 + (i + .5) * w, (a + c) / 2), (.036, w - .014, c - a), "holz_wand", .003, 1)
    b.rbox((x + sx * .02, (y0 + y1) / 2, z0 + .06), (.03, y1 - y0, .12), "stahl_gebuerstet", .003, 1)
    b.rbox((x + sx * .05, (y0 + y1) / 2, z1 - .03), (.08, y1 - y0, .06), "stahl_gebuerstet", .004, 1)
    b.rbox((x + sx * .045, (y0 + y1) / 2, z1 - .066), (.03, y1 - y0, .012), "leucht_linie", .002, 1)


def sockel(H, X, UP, D):
    b = H.z("sockel")
    for x0, x1 in ((-X, -7.3), (7.3, 44.2), (47.8, X)):
        b.rbox(((x0 + x1) / 2, 19.865, .07), (x1 - x0, .03, .14), "stahl_gebuerstet", .003, 1)
        b.rbox(((x0 + x1) / 2, 20.135, .07), (x1 - x0, .03, .14), "stahl_gebuerstet", .003, 1)
        b.rbox(((x0 + x1) / 2, 19.83, 4.52), (x1 - x0, .10, .05), "stahl_gebuerstet", .004, 1)
        b.rbox(((x0 + x1) / 2, 19.81, 4.49), (x1 - x0, .03, .012), "leucht_linie", .002, 1)
    for x, s in ((23.4, -1), (23.4, 1), (-14.0, -1), (-14.0, 1)):
        y0, y1 = (20.2, 45.8) if x > 0 else (40.0, 45.8)
        b.rbox((x + s * .095, (y0 + y1) / 2, .07), (.03, y1 - y0, .14), "stahl_gebuerstet", .003, 1)
        b.rbox((x + s * .11, (y0 + y1) / 2, .92), (.05, y1 - y0, .14), "holz_wand", .012)   # Rammschutz
    for x in np.arange(-X + .15, X, .32):                                                   # Lamellen über dem Glas an der Stirnseite entfallen
        pass


def giebel(H, X, D, UP, roof_z):
    """Senkrechte Holzlamellen über dem Glasband der Stirnwände."""
    b = H.z("giebel")
    for sx in (-1, 1):
        for y in np.arange(.4, D - .3, .32):
            zt = roof_z(y) - .05
            z0 = 7.62 if 2 < y < 44 else (UP + .1)
            if zt - z0 > .3:
                b.rbox((sx * (X - .15), y, (z0 + zt) / 2), (.09, .05, zt - z0), "lamelle", .004, 1)


def ringbank(H, x, y, z, R=1.5, seed=1, hoch=True):
    """Pflanzinsel um eine Stütze mit umlaufender Holzbank."""
    r = random.Random(seed)
    b = H.z("pflanzinsel")
    ri = R - .52
    b.revolve([(ri + .02, 0), (ri + .02, .10), None, (ri + .02, .10), (ri + .06, .12), (ri + .06, .60), (ri + .03, .63), (ri - .05, .63), (ri - .06, .50)], "flug_weiss", 56, "z", (x, y, z))
    b.revolve([(ri - .05, .54), (.30, .60)], "erde", 40, "z", (x, y, z))
    b.revolve([(ri + .065, .36), (ri + .065, .375)], "leucht_linie", 56, "z", (x, y, z))
    n = 72
    for i in range(n):                                                      # Sitzlatten
        a = TAU * i / n
        if i % 18 == 0:
            continue
        w = TAU * (ri + .10) / n - .006
        w2 = TAU * R / n - .008
        c, s = math.cos(a), math.sin(a)
        P = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
        q = [P(ri + .09, -w / 2, .455), P(R, -w2 / 2, .455), P(R, w2 / 2, .455), P(ri + .09, w / 2, .455)]
        u_ = [P(ri + .09, -w / 2, .415), P(R, -w2 / 2, .415), P(R, w2 / 2, .415), P(ri + .09, w / 2, .415)]
        b.flat(q, "holz_wand", n=(0, 0, 1))
        b.flat(u_, "holz_wand", n=(0, 0, -1))
        b.flat([q[1], q[2], u_[2], u_[1]], "holz_wand", n=(c, s, 0))
        b.flat([q[0], q[1], u_[1], u_[0]], "holz_wand", n=(s, -c, 0))
        b.flat([q[3], q[2], u_[2], u_[3]], "holz_wand", n=(-s, c, 0))
    for i in range(12):                                                     # Konsolen
        a = TAU * (i + .5) / 12
        b.add(Netz().rbox((ri + .28, 0, .385), (.46, .05, .055), "flug_metall", .006), at(x, y, z, a))
        b.add(Netz().rbox((ri + .10, 0, .27), (.04, .05, .25), "flug_metall", .006), at(x, y, z, a))
    H.extra.setdefault("zylinder", []).append([x, y, z, R - .03, .46])
    H.extra["zylinder"].append([x, y, z, ri, 1.2])
    rm = (ri + .30) / 2 + .04
    for i in range(9):
        a = TAU * i / 9 + r.random() * .3
        m = "calathea_orbifolia_01" if i % 3 else "anthurium_botany_01"
        H.ding(m, x + rm * math.cos(a), y + rm * math.sin(a), z + .56, r.random() * 360, scale=r.uniform(1.15, 1.5), fern=True)
    if hoch:
        for i in range(3):
            a = TAU * i / 3 + .5
            H.ding("pachira_aquatica_01", x + (rm + .06) * math.cos(a), y + (rm + .06) * math.sin(a), z + .54, r.random() * 360, scale=r.uniform(.85, 1.15), only=["_d"], solid=False, fern=True)


def werbetraeger(H, i, x, y, z, rz):
    """Freistehender Leuchtrahmen, beidseitig."""
    b = H.z("werbung")
    T = at(x, y, z, rz)
    q = Netz().rbox((0, 0, 1.42), (2.14, .17, 1.52), "flug_dunkel", .03, 3)
    q.rbox((0, 0, .03), (1.6, .46, .06), "stahl_gebuerstet", .012)
    for e in (-.72, .72):
        q.rbox((e, 0, .36), (.09, .10, .66), "stahl_gebuerstet", .012)
    q.rbox((0, 0, 2.20), (2.14, .20, .05), "stahl_gebuerstet", .01)
    b.add(q, T)
    for k, r in enumerate((0, math.pi)):
        P = T @ at(0, 0, 0, r) @ np.array([0, -.092, 1.42, 1])
        H.schirm(f"plakat_{11 + i * 2 + k}", *P[:3], 2.0, 1.3333, rz + r, 0, False)
    c, s = abs(math.cos(rz)), abs(math.sin(rz))
    H.wand(x - 1.07 * c - .1, y - 1.07 * s - .1, z, x + 1.07 * c + .1, y + 1.07 * s + .1, z + 2.2)


def flieger():
    """Papierflieger, 60 cm."""
    b = Netz()
    n, h = (0, .32, 0), .10
    for e in (-1, 1):
        for up in (1, -1):
            b.flat([n, (e * .20, -.28, .055), (e * .012, -.28, 0)], "papierflieger", n=(0, 0, up))
            b.flat([n, (e * .012, -.28, 0), (0, -.26, -h)], "papierflieger", n=(e * up, 0, 0))
    return b


def mobile(H, roof_z):
    """Zwei Schwärme Papierflieger an Drähten."""
    r = random.Random(5)
    w = H.z("mobile")
    for side in (-1, 1):
        for i in range(56):
            t = i / 55
            x = side * (7.5 + 10.5 * t) + r.uniform(-.5, .5)
            y = 5.8 + 2.6 * math.sin(t * 5.2 + side) + r.uniform(-1.1, 1.1)
            z = 6.7 + 2.9 * t + r.uniform(-.5, .5)
            yaw = -side * HALF + math.cos(t * 5.2 + side) * .8 + r.uniform(-.25, .25)
            H.viel("papierflieger", flieger, at(x, y, z, yaw, r.uniform(.05, .45)))
            w.tube([(x, y, z), (x, y, roof_z(y))], .0022, "flug_metall", 4, False)


def geldautomat(b, x, y, rz, mat="flug_navy"):
    q = Netz().rbox((0, .05, .98), (.86, .62, 1.96), mat, .03, 3)
    q.rbox((0, -.27, 1.62), (.78, .03, .42), "flug_dunkel", .01)
    text(q, "BANQUE", "BebasNeue", .17, "schild_weiss", at(0, -.288, 1.56), .004)
    q.rbox((0, -.24, 1.22), (.66, .10, .40), "stahl_gebuerstet", .012)
    q.rbox((-.08, -.294, 1.25), (.32, .01, .25), "schirm_sitz", .004)
    q.rbox((.22, -.30, 1.20), (.12, .02, .03), "leucht_gruen_klein", .004)
    q.rbox((0, -.31, .97), (.62, .24, .04), "stahl_gebuerstet", .01)
    for i in range(4):
        for k in range(3):
            q.rbox((-.10 + k * .045, -.36 + i * .036, .995), (.036, .028, .012), "flug_metall", .003, 1)
    q.rbox((.18, -.30, .86), (.24, .02, .05), "flug_dunkel", .004)
    q.rbox((0, -.262, .42), (.70, .012, .62), "flug_dunkel", .01)
    b.add(q, at(x, y, 0, rz))


def putzwagen(b, x, y, rz):
    q = Netz()
    q.rbox((0, 0, .22), (1.10, .50, .05), "flug_dunkel", .02)
    for e in (-.42, .42):
        for f in (-.18, .18):
            q.revolve([(.0005, -.018), (.07, -.016), (.07, .016), (.0005, .018)], "reifen", 16, "y", (e, f, .07))
            q.rbox((e, f, .16), (.05, .05, .08), "flug_metall", .006)
    q.rbox((-.28, 0, .62), (.46, .46, .72), "flug_grau", .04, 3)
    q.rbox((-.28, 0, 1.0), (.48, .48, .05), "schild_blau", .02)
    for z in (.45, .72):
        q.rbox((.22, 0, z), (.44, .44, .03), "flug_grau", .01)
    for i, m in enumerate(("koffer_gelb", "schild_blau", "tonne_gruen", "schild_rot")):
        q.revolve([(.0005, .735), (.04, .735), (.04, .90), (.014, .93), (.014, .97), (.0005, .975)], m, 16, "z", (.08 + i * .10, .08 * (-1) ** i, 0))
    q.rbox((.22, .02, .54), (.36, .30, .12), "papier", .03)
    q.revolve([(.0005, .25), (.13, .25), (.16, .52), (.15, .52), (.12, .28)], "warngelb", 24, "z", (.60, 0, 0))
    q.tube([(.58, 0, .30), (.66, .10, 1.45)], .013, "holz_wand", 8)
    q.tube([(-.52, -.2, .95), (-.60, -.2, 1.05), (-.60, .2, 1.05), (-.52, .2, .95)], .014, "flug_metall", 8)
    b.add(q, at(x, y, 0, rz))


def feuerkasten(b, x, y, z, rz):
    q = Netz().rbox((0, .06, 0), (.72, .16, .80), "schild_rot", .015)
    q.rbox((0, -.024, 0), (.62, .012, .70), "flug_dunkel", .006)
    q.rbox((0, -.032, .22), (.40, .006, .12), "schild_rot", .003)
    q.revolve([(.05, 0), (.20, .004), (.20, .010), (.05, .012)], "feuerrot", 28, "y", (0, -.034, -.10))
    q.rbox((.27, -.036, 0), (.02, .02, .14), "flug_metall", .004)
    b.add(q, at(x, y, z, rz))


def uhr(b, x, y, z, hang):
    """Hängende Bahnhofsuhr, beidseitig, zehn nach zwei."""
    b.revolve([(.0005, -.06), (.38, -.06), (.40, -.04), (.40, .04), (.38, .06), (.0005, .06)], "flug_dunkel", 48, "y", (x, y, z))
    for s in (-1, 1):
        T = at(x, y, z, 0 if s < 0 else math.pi)
        q = Netz().revolve([(.0005, 0), (.35, 0)], "papier", 48, "y", (0, -.0625, 0))
        for i in range(12):
            a = TAU * i / 12
            q.add(Netz().rbox((0, 0, .305), (.018 if i % 3 else .030, .003, .06), "schild_dunkel", .001, 1), at(0, -.065, 0) @ rot_y(a))
        for a, L, w in ((TAU * (2 + 1 / 6) / 12, .20, .026), (TAU * 10 / 60, .29, .018)):
            q.add(Netz().rbox((0, 0, L / 2 - .02), (w, .004, L), "schild_dunkel", .001, 1), at(0, -.069, 0) @ rot_y(a))
        q.revolve([(.0005, -.075), (.018, -.073), (.018, -.066)], "schild_rot", 16, "y")
        b.add(q, T)
    b.tube([(x, y, z + .40), (x, y, z + .40 + hang)], .02, "flug_metall", 10)


def rot_y(a):
    T = np.eye(4)
    T[0, 0] = T[2, 2] = math.cos(a)
    T[0, 2], T[2, 0] = math.sin(a), -math.sin(a)
    return T


def sprinkler():
    b = Netz().revolve([(.045, 0), (.045, -.006), (.012, -.010), (.010, -.035), (.026, -.040), (.026, -.043), (.0005, -.044)], "flug_metall", 14, "z")
    return b


def auslass():
    """Drallauslass der Lüftung."""
    b = Netz().rbox((0, 0, -.008), (.60, .60, .016), "flug_weiss", .004, 1)
    for i in range(16):
        b.add(Netz().rbox((.155, 0, -.018), (.19, .022, .006), "flug_dunkel", .002, 1), at(0, 0, 0, TAU * i / 16))
    return b


def kamera():
    b = Netz().revolve([(.09, 0), (.09, -.035), (.075, -.045)], "flug_weiss", 20, "z")
    b.revolve([(.072, -.045), (.062, -.085), (.035, -.108), (.0005, -.115)], "schirm", 20, "z")
    return b


def arbeitstheke(H, x0, x1, y, z):
    """Hohe Theke an der Glasfront mit Steckdosen und Leseleuchten."""
    b = H.z("theke")
    m, w = (x0 + x1) / 2, x1 - x0
    b.rbox((m, y, z + 1.06), (w, .52, .05), "holz_wand", .012)
    b.rbox((m, y + .20, z + 1.0), (w - .1, .05, .07), "flug_metall", .008)
    for x in np.linspace(x0 + .2, x1 - .2, max(2, int(w / 1.8) + 1)):
        b.rbox((x, y, z + .52), (.05, .40, 1.03), "stahl_gebuerstet", .008)
        b.rbox((x, y, z + .015), (.10, .50, .03), "stahl_gebuerstet", .008)
    b.tube([(x0 + .2, y - .12, z + .28), (x1 - .2, y - .12, z + .28)], .02, "stahl_gebuerstet", 10)
    n = int(w / .9)
    for i in range(n):
        x = x0 + (i + .5) * w / n
        b.rbox((x, y + .16, z + 1.11), (.18, .07, .06), "flug_dunkel", .01)
        b.rbox((x - .04, y + .124, z + 1.112), (.035, .003, .03), "leucht_gruen_klein", .001, 1)
        b.tube([(x + .30, y + .18, z + 1.08), (x + .30, y + .18, z + 1.42), (x + .30, y + .02, z + 1.50)], .008, "messing_matt", 8)
        b.rbox((x + .30, y - .02, z + 1.492), (.05, .16, .016), "messing_matt", .005)
        b.rbox((x + .30, y - .02, z + 1.482), (.036, .14, .006), "leucht_linie", .002, 1)
        H.ding("bar_chair_round_01", x, y - .50, z, i * 41 % 60 - 30)
    H.wand(x0, y - .26, z, x1, y + .26, z + 1.1)


def ausbau(H, X, D, UP, SLAB, roof_z, sky, hole, bin3, suitcase, duffel):
    r = random.Random(11)
    tragwerk(H, X, roof_z, sky)
    boden(H, X, UP, hole)
    sockel(H, X, UP, D)
    giebel(H, X, D, UP, roof_z)
    holzwand(H, -X + .11, .4, 19.7, 0, 4.9, 1)
    for x0, x1 in ((-14.0, -7.25), (7.25, 11.6)):
        pass
    for x, y in ((-55, 10.0), (-33, 10.0), (-11, 10.0), (11, 10.0), (33, 10.0)):
        ringbank(H, x, y, 0, 1.5, int(x) + 80)
    for x in (55, 33, -55):
        ringbank(H, x, 34.5, UP, 1.32, int(x) + 90, False)
    for i, (x, y, z, rz) in enumerate(((-19.8, 8.4, 0, .25), (28.0, 7.6, 0, -.25), (-47.5, 6.2, 0, HALF), (46.6, 34.5, UP, HALF), (-22.0, 26.9, UP, 0), (25.0, 33.0, 0, HALF))):
        werbetraeger(H, i, x, y, z, rz)
    mobile(H, roof_z)
    k = H.z("kleinteile")
    geldautomat(k, 34.3, 19.42, 0)
    geldautomat(k, 35.4, 19.42, 0, "flug_gruen")
    H.wand(33.8, 19.0, 0, 35.9, 19.9, 1.96)
    putzwagen(k, -37.0, 18.9, .15)
    H.wand(-37.7, 18.6, 0, -36.3, 19.2, 1.0)
    H.ding("WetFloorSign_01", -34.9, 17.4, 0, 25)
    H.ding("WetFloorSign_01", 24.6, 27.4, UP, -40)
    H.ding("CoffeeCart_01", 41.5, 2.9, 0, 180)
    H.ding("CoffeeCart_01", 40.8, 27.2, UP, 0)
    for x, y, z, rz in ((-52.6, 19.80, 1.25, 0), (31.6, 19.80, 1.25, 0), (49.3, 19.80, 1.25, 0), (-24.5, 20.20, 1.25, math.pi), (27.3, 20.20, 1.25, math.pi), (23.28, 24.5, 1.25, -HALF)):
        feuerkasten(k, x, y, z, rz)
        H.ding("korean_fire_extinguisher_01", x + .62 * math.cos(rz), y - .14 * math.cos(rz) + .62 * math.sin(rz), 0, math.degrees(rz))
    uhr(k, -27.0, 8.5, 4.6, roof_z(8.5) - 5.0)
    uhr(k, 27.0, 5.0, 4.6, roof_z(5.0) - 5.0)
    uhr(k, 27.0, 34.0, UP + 3.4, roof_z(34) - UP - 3.8)
    uhr(k, -47.0, 34.0, UP + 3.4, roof_z(34) - UP - 3.8)
    for x in np.arange(-63, 64, 3.0):                                       # Technik in der niedrigen Decke
        for y in (24.5, 30.2, 36.5, 43.0):
            if hole[0] - 1 < x < hole[2] + 1 and hole[1] - 1 < y < hole[3] + 1:
                continue
            H.viel("sprinkler", sprinkler, at(x + 1.5, y, UP - SLAB))
            if int(x) % 2:
                H.viel("auslass", auslass, at(x + 1.5, y + 1.6, UP - SLAB))
    for x, y in ((-50, 22), (-30, 22), (-5, 24), (5, 24), (30, 24), (45, 30), (60, 30), (-20, 34), (-50, 40), (0, 38)):
        H.viel("kamera", kamera, at(x, y, UP - SLAB))
    for x in (-20.0, 20.4):
        bin3(H.z("muell"), x, 7.0, 0, math.pi)
        H.wand(x - .57, 6.78, 0, x + .57, 7.22, 1.0)
    for x, y in ((34.0, 43.0 - 3), (48.2, 30.0), (-12.2, 30.0), (-29.0, 40.0)):
        bin3(H.z("muell"), x, y, UP, 0)
        H.wand(x - .57, y - .22, UP, x + .57, y + .22, UP + 1.0)
    arbeitstheke(H, 33.0, 41.0, 45.15, UP)
    arbeitstheke(H, -17.0, -10.0, 45.15, UP)
    # Gepäck bei den Sitzen
    kinds = [("koffer_b", lambda: suitcase()), ("koffer_r", lambda: suitcase(.42, .25, .58, "koffer_rot")), ("koffer_s", lambda: suitcase(.50, .30, .74, "flug_metall")), ("koffer_g", lambda: suitcase(.40, .24, .55, "koffer_gelb")), ("tasche_g", lambda: duffel()), ("tasche_n", lambda: duffel("stoff_blau"))]
    for x, y, z in ((-25.6, 3.7, 0), (-14.5, 5.9, 0), (17.6, 3.6, 0), (25.7, 5.9, 0), (-31.0, 9.0, 0), (9.6, 9.0, 0), (31.7, 28.7, UP), (39.2, 36.2, UP), (43.3, 30.9, UP), (46.7, 41.2, UP), (-17.9, 31.0, UP), (-21.6, 36.2, UP), (-25.4, 28.8, UP), (3.0, 31.7, UP),
                    (-57.9, 24.8, 0), (-50.0, 32.2, 0), (-41.8, 24.8, 0), (-34.0, 32.2, 0), (-26.0, 24.8, 0), (61.0, 36.8, 0)):
        for j in range(r.randint(1, 3)):
            n, fn = kinds[r.randrange(6)]
            H.viel(n, fn, at(x + j * .58 + r.uniform(-.05, .05), y + r.uniform(-.12, .12), z, r.uniform(-.5, .5)))
    for x, y, z in ((-24.6, 4.42, 0), (16.3, 5.18, 0), (30.3, 30.42, UP), (37.2, 34.58, UP), (-16.6, 35.42, UP), (-52.3, 26.42, 0), (-36.0, 30.58, 0)):   # liegen gelassene Zeitungen
        q = Netz()
        for j in range(3):
            q.add(Netz().rbox((0, 0, .004 + j * .004), (.29, .38, .003), "papier" if j < 2 else "papier_bunt", .001, 1), at(0, 0, 0, j * .12))
        k.add(q, at(x, y, z + .462, r.uniform(-1, 1)))


def aktionstisch(H, F, x, y, seed, wares=0):
    """Runder Stufentisch mit Flakons und einem großen Schaustück obenauf."""
    r = random.Random(seed)
    b = H.z("dutyfree")
    stufen = ((.78, 0, .46), (.54, .46, .74), (.30, .74, 1.02))
    for R, z0, z1 in stufen:
        b.revolve([(R - .02, z0 + .02), (R - .02, z1 - .05)], "karton_schwarz", 44, "z", (x, y, 0))
        b.revolve([(R - .02, z1 - .05), (R, z1 - .05), None, (R, z1 - .05), (R, z1 - .006), (R - .006, z1), None, (R - .006, z1), (.0005, z1)], "marmor_dunkel", 44, "z", (x, y, 0))
        b.revolve([(R - .017, z1 - .075), (R - .017, z1 - .052)], "leucht_linie", 44, "z", (x, y, 0))
    arten = ["duft_rosa", "duft_gold", "duft_blau", "duft_gruen", "duft_klar"]
    for (R, _, z), n in zip(stufen, (26, 16, 0)):
        m = arten[r.randrange(5)]
        for i in range(n):
            if i % 7 == 6:
                m = arten[r.randrange(5)]
                continue
            a = i * math.tau / n
            k = (seed + i // 7) % 3
            cap = ("messing", "flug_metall", "flug_dunkel")[k]
            H.viel(f"flakon{k}_{m}", lambda: F.flacon(k, m, cap), at(x + (R - .10) * math.cos(a), y + (R - .10) * math.sin(a), z, a + math.pi / 2))
    b.add(F.flacon(seed % 3, arten[seed % 5]), at(x, y, 1.02, .4) @ np.diag([4.2, 4.2, 4.2, 1]))
    H.wand(x - .62, y - .62, 0, x + .62, y + .62, 1.02)


def laeden(H, F, UP, SLAB):
    """Duty-free, Gepäckausgabe und Wartebereich im Erdgeschoss dichter einrichten."""
    HP = math.pi / 2
    b = H.z("dutyfree")
    b.flat([(-13.9, 30.5, .003), (-1.75, 30.5, .003), (-1.75, 45.9, .003), (-13.9, 45.9, .003)], "holz_boden", n=(0, 0, 1))
    b.rbox((-1.75, 38.2, .003), (.04, 15.4, .008), "messing", .001, 1)
    for x, y, rz, w, m in ((-13.66, 33.1, HP, 4.8, "duft"), (-13.66, 42.7, HP, 5.6, "wein"), (-10.6, 30.74, math.pi, 5.6, "schoko"), (9.5, 30.74, math.pi, 3.6, "duft"), (9.3, 45.55, 0, 3.6, "schoko")):
        F.gondola(H, x, y, 0, rz, w, 2.05, m, int(x * 7 + y) + 300, False)
    for x, y, s in ((-.75, 36.6, 4), (9.6, 42.2, 6)):
        aktionstisch(H, F, x, y, s)
    for y in (32.2, 36.2, 40.2, 43.6):                                      # Stromschienen mit Strahlern
        b.rbox((-3.0, y, UP - SLAB - .16), (20.0, .035, .035), "flug_dunkel", .004, 1)
        for x in np.arange(-12.4, 7, 3.2):
            b.tube([(x, y, UP - SLAB), (x, y, UP - SLAB - .15)], .008, "flug_dunkel", 6)
        for i, x in enumerate(np.arange(-12.0, 7, 1.6)):
            e = 1 if i % 2 else -1
            b.tube([(x, y, UP - SLAB - .19), (x, y + e * .10, UP - SLAB - .34)], .045, "flug_dunkel", 12)
            b.tube([(x, y + e * .098, UP - SLAB - .337), (x, y + e * .102, UP - SLAB - .343)], .036, "leucht_linie", 12)
    # Gepäckausgabe
    k = H.z("kleinteile")
    for y in (27.0, 36.5):
        for q in (((36.6, y - 3.1), (47.4, y - 2.75)), ((36.6, y + 2.75), (47.4, y + 3.1)), ((36.25, y - 3.1), (36.6, y + 3.1)), ((47.4, y - 3.1), (47.75, y + 3.1))):
            (x0, y0), (x1, y1) = q
            k.flat([(x0, y0, .004), (x1, y0, .004), (x1, y1, .004), (x0, y1, .004)], "granit_dunkel", n=(0, 0, 1))
    for x in (33.0, 55.0):
        ringbank(H, x, 34.5, 0, 1.32, int(x) + 40, False)
    for i, (x, y, rz) in enumerate(((52.0, 27.5, HP), (34.2, 28.6, HP))):
        werbetraeger(H, 6 + i, x, y, 0, rz)
    F.counter(H, "kleinteile", 25.9, 40.4, 0, HP, 4.4, .8, 1.05, "flug_navy", "marmor_dunkel")
    H.ding("classic_laptop", 25.9, 39.5, 1.07, 270)
    k.rbox((23.55, 40.4, 1.6), (.06, 6.2, 3.2), "holz_wand", .01)
    k.rbox((23.62, 40.4, 2.75), (.10, 4.6, .62), "schild_dunkel", .012)
    text(k, "Service bagages", "BebasNeue", .36, "schild_gelb", at(23.68, 40.4, 2.62, HP), .006)
    for i in range(7):
        n = ("koffer_b", "koffer_r", "koffer_s", "koffer_g")[i % 4]
        H.viel(n, None, at(24.0, 38.2 + i * .72, 0, HP + .1 * (i % 3 - 1)))
    for x, y in ((64.9, 45.0), (24.4, 45.0), (24.6, 21.2), (52.5, 45.0)):
        F.palme(H, "kleinteile", x, y, 0, x * 7, 1.1)
    # Wartebereich an den Gates 3 und 4
    for x in (-33.0, -55.0):
        ringbank(H, x, 34.5, 0, 1.32, int(x) + 140, False)
    arbeitstheke(H, -32.0, -24.0, 45.15, 0)
    for i, (x, y, rz) in enumerate(((-47.0, 33.7, HP), (-20.0, 33.7, HP))):
        werbetraeger(H, 8 + i, x, y, 0, rz)
    H.ding("CoffeeCart_01", -21.4, 41.6, 0, 90)
    for x, y in ((-24.6, 41.2), (-27.4, 42.0), (-30.2, 41.2)):
        H.ding("round_wooden_table_02", x, y, 0, x * 5)
        for a in (20, 140, 260):
            H.ding("dining_chair_02", x + .85 * math.cos(math.radians(a)), y + .85 * math.sin(math.radians(a)), 0, a + 90)
