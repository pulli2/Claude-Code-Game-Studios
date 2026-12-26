"""Vorfeld des Flughafens am Strand: Tower, Feuerwache, Bahn, Markierungen, Vorfahrt, Schriftzug.

Aufruf: python flugvorfeld_strand.py <zielordner>  ->  vorfeld_strand.glb, vorfeld_strand.json
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flugvorfeld as V  # noqa: E402
import fluggeraete as G  # noqa: E402
import flughafen_strand as S  # noqa: E402
from flughafen import Bau, sign  # noqa: E402
from flugkern import *  # noqa: E402,F403

HALF = math.pi / 2
V.BAHN.update(y=370.0, x0=-900.0, x1=700.0, b=45.0)
V.QUER = (-860.0, -60.0, 660.0)
STAENDE = [("mittel", -34.0, 62.0, "1", 18.0), ("regio", 0.0, 60.0, "2", 14.0), ("klein", 24.0, 62.0, "3", 8.0), ("klein", 92.0, 66.0, "4", 8.0), ("mittel", 62.0, 62.0, "5", 18.0), ("regio", -74.0, 60.0, "6", 14.0)]
TUEREN = [(-29.0, 67.0), (3.0, 64.8), (21.0, 66.5)]                     # Fuß der Treppe am Flugzeug zu Gate 1 bis 3
GATES = (-24.0, -12.0, 0.0)


def linien(H):
    m = H.z("markierung")
    q = lambda x0, y0, x1, y1, mat="markierung", z=.0: m.flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, n=(0, 0, 1))
    ty = V.ROLLWEG["y"]
    q(-94, 127.85, 94, 128.15, "markierung_gelb")
    for art, x, ny, nr, r in STAENDE:
        q(x - .15, ny + 3, x + .15, 128, "markierung_gelb")
        q(x - 3, ny + 5.35, x + 3, ny + 5.65, "markierung_gelb")
        g = Netz()
        text(g, nr, "BebasNeue", 4, "markierung_gelb", at(0, 0, 0), 0)
        m.add(g, at(x + 3.4, 108, 0, math.pi) @ at(0, 0, 0, 0, -HALF))
    for x in (-91, -55, -15.6, 15.6, 41, 82.6, 102):
        q(x - .12, 60, x + .12, 118, "markierung_rot")
    q(-91, 117.9, 102, 118.1, "markierung_rot")
    for x in (84.0, -84.0):
        q(x - .15, 128, x + .15, ty, "markierung_gelb")
    # Sperrfläche vor der Feuerwache
    for x0, y0, x1, y1 in ((107.6, 79.6, 129.4, 79.85), (107.6, 91.8, 129.4, 92.05), (107.6, 79.6, 107.85, 92.05), (129.15, 79.6, 129.4, 92.05)):
        q(x0, y0, x1, y1, "markierung_rot")
    for i in range(-5, 11):
        a = [(108 + i * 2.1 + t, 79.85 + t) for t in (0, 11.95)]
        if a[0][0] > 129 or a[1][0] < 108:
            continue
        lo, hi = max(0, 108 - a[0][0]), min(11.95, 129 - a[0][0])
        P = [(a[0][0] + lo, 79.85 + lo), (a[0][0] + hi, 79.85 + hi)]
        mitte = 85.85
        for t0, t1 in ((lo, min(hi, mitte - 1.7 - 79.85)), (max(lo, mitte + 1.7 - 79.85), hi)):
            if t1 > t0:
                V.ribbon(m, np.array([(a[0][0] + t0, 79.85 + t0), (a[0][0] + t1, 79.85 + t1)], float), .10, "markierung_gelb")
    g = Netz()
    text(g, "FIRE  RESCUE", "BebasNeue", 2.6, "markierung", at(0, 0, 0), 0)
    m.add(g, at(118.5, 86.8, 0, math.pi) @ at(0, 0, 0, 0, -HALF))
    # Fahrstraße
    for y in (54.0, 58.6):
        q(-98, y, 98, y + .15)
    for x in np.arange(-96, 96, 6):
        q(x, 56.25, x + 3, 56.4)
    # Standkreise in den Farben der Linien und Muschelbögen am Rand des Vorfelds
    for (art, x, ny, nr, r), c in zip(STAENDE, ("markierung_rot", "markierung_tuerkis", "markierung_gelb", "markierung_gelb", "markierung_rot", "markierung_tuerkis")):
        t = np.linspace(0, TAU, 41)
        P = np.array([[(x + rr * math.cos(a), ny - 3.6 + rr * math.sin(a), 0) for a in t] for rr in (1.25, 1.6)])
        m.grid(P, c, flip=bool(np.concatenate(Netz().grid(P, "x").N)[5][2] < 0))
        g = Netz()
        text(g, nr, "BebasNeue", 1.5, "markierung", at(0, 0, 0), 0)
        m.add(g, at(x, ny - 4.15, 0, math.pi) @ at(0, 0, 0, 0, -HALF) @ at(0, 0, -.55) if False else at(x, ny - 3.1, 0, math.pi) @ at(0, 0, 0, 0, -HALF))
    # Fußwege von den Gates zu den Flugzeugen: türkises Band mit weißen Kanten
    def weg(P, b=1.5):
        P = np.array(P, float)
        V.ribbon(m, P, b, "markierung_tuerkis")
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        n = np.stack([-d[:, 1], d[:, 0]], 1)
        for e in (-1, 1):
            V.ribbon(m, P + n * e * (b + .10), .10, "markierung")
    for gx, (tx, ty_) in zip(GATES, TUEREN):
        s = np.linspace(0, 1, 22)
        w = 3 * s ** 2 - 2 * s ** 3
        weg(np.stack([gx + (tx - gx) * w, 44.2 + (ty_ - 1.0 - 44.2) * s], 1))
    s = np.linspace(0, 1, 6)
    weg(np.stack([np.full(6, 24.0), 44.2 + 9.4 * s], 1))
    for gx, (tx, ty_) in zip(GATES, TUEREN):                             # Zebra über die Fahrstraße
        for y in (54.5, 55.5, 56.6, 57.6):
            f = (y - 44.2) / (ty_ - 45.2)
            c = gx + (tx - gx) * (3 * f ** 2 - 2 * f ** 3)
            q(c - 1.4, y, c + 1.4, y + .5, "markierung", .003)


def vorfahrt(H):
    """Vorfahrt: Poller, Haltestelle, Taxistand, Schriftzug im Palmengarten, Wegweiser zur Bahn."""
    b = H.z("vorplatz")
    for x in np.arange(-40.5, 42, 3.0):
        if any(abs(x - c) < 1.4 for c in (-24, 0, 24)):
            continue
        b.revolve([(.13, 0), (.13, .03), (.10, .05), (.10, .70), (.085, .78), (.0005, .82)], "strand_weiss", 18, "z", (x, -11.3, 0))
        b.revolve([(.102, .52), (.102, .64)], ("strand_koralle", "strand_tuerkis", "strand_gelb")[int(round(x / 3)) % 3], 18, "z", (x, -11.3, 0))
        H.wand(x - .1, -11.4, 0, x + .1, -11.2, .8)
    sign(b, -24, -9.6, 3.9, 0, [("text", "Abflug  Departures", "schild_gelb"), ("icon", "flug")], h=.5, hang=1.0)
    sign(b, 24, -9.6, 3.9, 0, [("icon", "koffer"), ("text", "Ankunft  Arrivals", "schild_gelb")], h=.5, hang=1.0)
    # Haltestelle: Holzdach auf zwei Stützen
    for x, wort in ((50.0, "BUS"), (-50.0, "TAXI")):
        for e in (-1.9, 1.9):
            b.tube([(x + e, -9.0, 0), (x + e, -9.0, 2.65)], .06, "strand_weiss", 14)
        P = np.array([[(x + u, -9.0 + v, 2.62 + .32 * math.cos(v * .8) + d) for v in np.linspace(-1.5, 1.5, 9)] for u in (-2.8, 2.8) for d in (0,)])
        b.grid(P, "holz_leim", flip=bool(np.concatenate(Netz().grid(P, "x").N)[0][2] > 0))
        P = P + np.array([0, 0, .07])
        b.grid(P, "strand_dach", flip=bool(np.concatenate(Netz().grid(P, "x").N)[0][2] < 0))
        for v in (-1.5, 1.5):
            z = 2.62 + .32 * math.cos(v * .8)
            b.rbox((x, -9.0 + v, z + .035), (5.6, .05, .10), "strand_koralle" if x > 0 else "strand_gelb", .012)
        b.rbox((x, -8.7, .45), (3.2, .42, .06), "holz_leim", .015)
        for e in (-1.2, 1.2):
            b.rbox((x + e, -8.7, .21), (.08, .32, .42), "strand_weiss", .01)
        H.wand(x - 1.6, -8.9, 0, x + 1.6, -8.5, .48)
        for e in (-1.9, 1.9):
            H.wand(x + e - .06, -9.06, 0, x + e + .06, -8.94, 2.6)
        b.tube([(x - 3.4, -10.6, 0), (x - 3.4, -10.6, 2.9)], .04, "flug_metall", 10)
        b.rbox((x - 3.4, -10.6, 2.75), (.86, .06, .56), "schild_blau" if x > 0 else "schild_gelb", .03)
        for k, a in ((-.034, 0), (.034, math.pi)):
            text(b, wort, "BebasNeue", .34, "schild_weiss" if x > 0 else "strand_tief", at(x - 3.4, -10.6 + k, 2.63, a), 0)
    # Schranken an den beiden Parkplätzen
    for i, x in enumerate((-37.4, 32.6)):
        b.rbox((x, -23.0, .55), (.36, .36, 1.1), "strand_koralle", .04, 3)
        b.rbox((x, -23.2, .9), (.22, .03, .22), "flug_dunkel", .01)
        q = Netz()
        for k in range(8):
            q.rbox((.35 + k * .62, 0, 0), (.62, .05, .10), "schild_weiss" if k % 2 else "strand_koralle", .006, 1)
        H.teil(f"schranke_{i}", q, at(x, -23.0, .98), art="dreh", achse="y", grad=-84, text="Schranke", griff=[1.2, .6, .9])
        H.wand(x - .2, -23.2, 0, x + .2, -22.8, 1.1)
    # Mauer für den großen Schriftzug, die Buchstaben entstehen in Godot
    for e in (-1, 1):
        x0, x1 = (9.4, 27.6) if e > 0 else (-27.6, -9.4)
        b.rbox(((x0 + x1) / 2, -30.0, .30), (x1 - x0, .9, .60), "strand_wand", .03)
        b.rbox(((x0 + x1) / 2, -30.0, .62), (x1 - x0 + .1, 1.0, .06), "holz_leim", .012)
        b.rbox(((x0 + x1) / 2, -30.46, .55), (x1 - x0 - .2, .02, .02), "leucht_linie", .003, 1)
        H.wand(x0, -30.45, 0, x1, -29.55, 2.2 if e > 0 else .65)
    # Wegweiser zur Bahnstation
    for x, y, rz in ((44.6, -6.2, 0), (120.0, -40.0, -.9)):
        b.tube([(x, y, 0), (x, y, 3.0)], .05, "strand_weiss", 12)
        sign(b, x, y - .0, 2.75, rz, [("icon", "pfeil", -HALF), ("text", "Bahn  Station", "schild_gelb")], h=.44)
        H.wand(x - .06, y - .06, 0, x + .06, y + .06, 3)


def geraete(H):
    r = random.Random(4)
    b = H.z("geraete")
    for art, x, y, nr, w in STAENDE[:3]:
        for e in (-1, 1):
            H.viel("kegel", G.kegel, at(x + e * w * .98, y + 21 + r.uniform(-1, 1), 0, r.random() * 3))
            H.viel("kegel", G.kegel, at(x + e * w * .45, y + 12, 0, r.random() * 3))
    for x, y in ((-34, 66.4), (0, 62.6)):
        H.viel("bremsklotz", G.bremsklotz, at(x, y, 0))
    for i in range(6):
        H.viel("uld_wagen" if i % 3 else "leer_wagen", G.transportwagen if i % 3 else (lambda: G.transportwagen(False)), at(30.6 + i * 3.9, 48.6, 0))
    H.wand(28.7, 47.6, 0, 52.2, 49.6, 2.1)
    for x, y, a in ((-42.0, 63.5, .1), (9.5, 65.0, -.2)):
        H.viel("bodenstrom", G.bodenstrom, at(x, y, 0, a))
        H.wand(x - .9, y - 1.4, 0, x + .9, y + 1.4, 1.5)
    H.viel("klimawagen", G.klimawagen, at(-44.5, 70.0, 0, .1))
    H.wand(-45.6, 68.4, 0, -43.4, 71.6, 1.8)
    for x, y, m, t in ((90.0, 49.0, "strand_tuerkis", "SUNROCK CARGO"), (90.0, 46.2, "flug_koralle", "CORAIL"), (-92.0, 47.0, "strand_gelb", "ALIZÉ")):
        b.add(G.seecontainer(m, t), at(x, y, 0))
        H.wand(x - 3.05, y - 1.25, 0, x + 3.05, y + 1.25, 2.6)
    for x, y in ((-18.5, 58.0 + 2.2), (15.6, 60.4), (-55, 60.4), (40, 60.4), (84, 60.4)):
        H.viel("loeschwagen", G.loeschwagen, at(x, y, 0, r.uniform(-.4, .4)))
        H.wand(x - .3, y - .25, 0, x + .3, y + .3, 1.3)
    for x in range(-90, 96, 24):
        G.hydrant(b, x + 3.0, 121.5, .36)
    b.rbox((0, 60.0 - .6, .004), (196, .22, .012), "flug_dunkel", .001, 1)


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = Bau("vorfeld_strand")
    V.tower(H, 64.0, 18.0, 24.0, True)
    V.firestation(H, 108.0, 129.0, 60.0, 78.0)
    w = H.fest["wache"]
    w.mats = ["strand_wand" if m == "klinker_rot" else m for m in w.mats]
    for x, s in ((107.835, -1), (129.165, 1)):                             # Wandbilder an den Seiten der Feuerwache
        S.welle(H, 60.0, 78.0, x, .05, 5.95, 77 + s, s, (70.0, 3.0, .8), "wache_bild", True)
    S.welle(H, 108.0, 129.0, 59.835, .05, 5.95, 80, -1, (119.0, 3.0, .8), "wache_bild")
    V.markings(H, ("27", "09"), False)
    linien(H)
    V.lights(H, ("27", "09"), (-120.0, 262.0), ((-126.0, 150.0), (-30.0, 152.0), (36.0, 152.0), (126.0, 150.0)), 104)
    vorfahrt(H)
    geraete(H)
    V.zaun(H, (-42.4, 20), (-300, 20))
    V.zaun(H, (42.4, 30), (300, 30))
    H.fertig(out, "vorfeld_strand")


if __name__ == "__main__":
    main(sys.argv[1])
