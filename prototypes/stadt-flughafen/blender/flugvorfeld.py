"""Alles außerhalb des Terminals: Fluggastbrücken, Tower, Hangar, Feuerwache, Vorfeldfahrzeuge, Bahnmarkierung und Lichter.

Aufruf: python flugvorfeld.py <zielordner>  ->  vorfeld.glb/.json, fahrzeuge.glb/.json
Achsen wie flughafen.py. Fahrzeuge: x rechts, y vorn, z oben, Ursprung am Boden.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flugkern import *  # noqa: E402,F403
from flughafen import Bau, HALF, counter, cart, duffel, picto, railing, sign, suitcase  # noqa: E402

BAHN = dict(y=370.0, x0=-500.0, x1=2700.0, b=45.0)
ROLLWEG = dict(y=185.0, b=23.0)
QUER = (-460.0, 1100.0, 2640.0)


# ---- Fluggastbrücken -------------------------------------------------------------------------------------------------------
def tube_box(b, w, h, y0, y1, z0, mat, open_ends=True, frames=1.45, glass=True, t=.05, handrail=True):
    """Tunnelabschnitt entlang y: Boden, Decke, Seitenwände mit Fensterband."""
    L = y1 - y0
    b.rbox((0, (y0 + y1) / 2, z0 - .06), (w, L, .12), mat, .01)
    b.rbox((0, (y0 + y1) / 2, z0 + .003), (w - .10, L, .006), "kabine_gang", .001, 1)
    b.rbox((0, (y0 + y1) / 2, z0 + h + .04), (w, L, .08), mat, .02)
    b.rbox((0, (y0 + y1) / 2, z0 + h - .004), (.16, L - .3, .02), "kabine_licht", .004, 1)
    for e in (-1, 1):
        x = e * (w / 2 - t / 2)
        if glass:
            b.rbox((x, (y0 + y1) / 2, z0 + .42), (t, L, .84), mat, .008)
            b.rbox((x, (y0 + y1) / 2, z0 + h - .14), (t, L, .28), mat, .008)
            b.flat([(x, y0, z0 + .84), (x, y1, z0 + .84), (x, y1, z0 + h - .28), (x, y0, z0 + h - .28)], "glas_halle", n=(e, 0, 0))
            n = max(1, round(L / frames))
            for i in range(n + 1):
                b.rbox((x, y0 + .03 + (L - .06) * i / n, z0 + h / 2), (t + .02, .06, h), mat, .008)
        else:
            b.rbox((x, (y0 + y1) / 2, z0 + h / 2), (t, L, h), mat, .008)
        b.rbox((x + e * .04, (y0 + y1) / 2, z0 + .02), (.05, L, .22), "flug_grau", .01)
        if handrail:
            b.tube([(x - e * .08, y0 + .1, z0 + .95), (x - e * .08, y1 - .1, z0 + .95)], .018, "flug_metall", 10)


def bridge(H, n, rot, cab, sill, LA, LB, color):
    """Brücke n: rot = Rotunde (x, y), cab = Kabine angedockt, sill = Schwellenhöhe des Flugzeugs."""
    F = 5.0
    b = Netz()
    rx, ry = rot
    d = np.array([cab[0] - rx, cab[1] - ry])
    Ld = float(np.linalg.norm(d))
    yaw = math.atan2(d[1], d[0]) - HALF
    # Übergang am Gebäude
    c = Netz()
    tube_box(c, 2.5, 2.45, 46.1 - ry, -1.5, 0, "flug_weiss")
    b.add(c, at(rx, ry, F))
    # Rotunde
    R = 1.85
    seg = [(yaw + HALF + .74, 1.5 * math.pi - .74), (1.5 * math.pi + .74, yaw + HALF + TAU - .74)]
    for a0, a1 in seg:
        m = max(3, int((a1 - a0) / .16))
        for r, z0, z1, mat in ((R, 0, .84, "flug_weiss"), (R - .05, .84, 0, "flug_weiss"), (R, 2.17, 2.45, "flug_weiss"), (R - .05, 2.45, 2.17, "flug_weiss")):
            b.revolve([(r, F + z0), (r, F + z1)], mat, m, "z", (rx, ry, 0), a0, a1)
        b.revolve([(R - .025, F + .84), (R - .025, F + 2.17)], "glas_halle", m, "z", (rx, ry, 0), a0, a1)
        for k in range(m // 3 + 1):
            a = a0 + (a1 - a0) * k / (m // 3)
            b.rbox((0, 0, F + 1.225), (.08, .07, 2.45), "flug_weiss", .01, 2, at(rx + (R - .02) * math.cos(a), ry + (R - .02) * math.sin(a), 0, a))
    b.revolve([(.0005, F - .20), (R + .06, F - .20), None, (R + .06, F - .20), (R + .06, F), None, (R + .06, F), (.0005, F)], "flug_grau", 48, "z", (rx, ry, 0))
    b.revolve([(R - .06, F + .004), (.0005, F + .004)], "kabine_gang", 48, "z", (rx, ry, 0))
    b.revolve([(.0005, F + 2.45), (R + .10, F + 2.45), None, (R + .10, F + 2.45), (R + .10, F + 2.60), None, (R + .10, F + 2.60), (.0005, F + 2.78)], "flug_weiss", 48, "z", (rx, ry, 0))
    b.revolve([(.0005, F + 2.446), (.45, F + 2.446)], "kabine_licht", 32, "z", (rx, ry, 0))
    b.revolve([(1.1, -.1), (1.1, .25), (.42, .45), (.38, F - 1.0), (1.2, F - .2)], "flug_grau", 32, "z", (rx, ry, 0))
    H.B.put(f"brfest_{n}", b)
    H.wand(rx - .45, ry - .45, 0, rx + .45, ry + .45, F - .3)
    # Außentunnel (dreht um die Rotunde), Innentunnel mit Kabine
    a = Netz()
    tube_box(a, 2.45, 2.42, 0, LA, 0, "flug_weiss", handrail=False)
    a.rbox((0, LA / 2, 2.62), (1.0, LA - .6, .16), "flug_grau", .02)
    for e in (-1, 1):
        a.rbox((e * 1.262, LA * .5, .42), (.02, LA - .4, .46), color, .004)
    text(a, "Gate " + str(n), "BebasNeue", .42, "schild_weiss", at(1.274, LA * .5, .28, HALF), .003)
    text(a, "Gate " + str(n), "BebasNeue", .42, "schild_weiss", at(-1.274, LA * .5, .28, -HALF), .003)
    H.B.put(f"brueckea_{n}", a, at(rx, ry, F, yaw), local=True)     # Lage und Neigung setzt Godot
    tn = Netz()
    tube_box(tn, 2.16, 2.26, -LB, 0, 0, "flug_weiss")
    tn.rbox((0, -LB - .16, -.035), (2.0, .36, .012), "riffelblech", .003, 1, at(0, -LB - .16, -.035, 0, .19) @ at(0, LB + .16, .035))
    H.B.put(f"brueckeb_{n}", tn, at(cab[0], cab[1], sill, yaw), local=True)
    X0, X1, Y0, Y1, h = -1.40, 2.45, -2.35, 1.15, 2.55
    k = Netz()
    k.rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, .0), (X1 - X0, Y1 - Y0, .14), "flug_grau", .02)
    k.rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, .073), (X1 - X0 - .1, Y1 - Y0 - .1, .006), "gummiboden", .001, 1)
    k.rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, .07 + h + .08), (X1 - X0 + .16, Y1 - Y0 + .16, .18), "flug_weiss", .05, 3)
    k.rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, .07 + h - .012), (1.2, .5, .02), "kabine_licht", .004)
    def wall(p, r, solid=False):
        p, r = np.array(p, float), np.array(r, float)
        L = np.linalg.norm(r - p)
        T = at(p[0], p[1], .07, math.atan2(*(r - p)[::-1]))
        w = Netz()
        w.rbox((L / 2, 0, .45), (L, .06, .90), "flug_weiss", .01)
        w.rbox((L / 2, 0, h - .12), (L, .06, .24), "flug_weiss", .01)
        w.flat([(0, 0, .9), (L, 0, .9), (L, 0, h - .24), (0, 0, h - .24)], "glas_halle", n=(0, -1, 0))
        for i in range(max(1, round(L / 1.2)) + 1):
            w.rbox((i * L / max(1, round(L / 1.2)), 0, h / 2), (.07, .08, h), "flug_weiss", .01)
        k.add(w, T)
    wall((X0, Y1), (X1, Y1))
    wall((X1, Y0), (X1, Y1))
    dirx = (rx - cab[0]) / (cab[1] - ry)
    mx, hw = -Y0 * dirx, 1.08 / math.cos(yaw)
    wall((X0, Y0), (mx - hw, Y0))
    if X1 - mx - hw > .12:
        wall((mx + hw, Y0), (X1, Y0))
    k.rbox((X0, -2.18, .07 + h / 2), (.10, .34, h), "flug_weiss", .01)
    k.rbox((X0, .98, .07 + h / 2), (.10, .34, h), "flug_weiss", .01)
    # Bedienpult
    k.rbox((X0 + .55, .82, .57), (.62, .42, 1.0), "flug_grau", .03, 3)
    k.rbox((X0 + .55, .74, 1.10), (.66, .50, .05), "flug_dunkel", .015, 2, at(X0 + .55, .74, 1.10, 0, -.35) @ at(-X0 - .55, -.74, -1.10))
    for i, m in enumerate(("leucht_gruen_klein", "schalter_rot", "leucht_amber_klein", "schalter_weiss")):
        k.rbox((X0 + .36 + i * .10, .66, 1.115), (.05, .05, .03), m, .006)
    H.B.put(f"brueckek_{n}", k, at(cab[0], cab[1], sill - .073), local=True)
    j = Netz().revolve([(.0005, 0), (.022, 0), (.014, .03), (.012, .10), (.024, .14), (.020, .17), (.0005, .175)][::1], "flug_dunkel", 14, "z")
    H.teil(f"brueckenhebel_{n}", j, at(cab[0], cab[1], sill - .073) @ at(X0 + .74, .80, 1.12), art="knopf", weg=[0, .02, 0], text="Brücke andocken / abdocken", aktion=f"bruecke:{n}", griff=[.55, .40, .45])
    # Faltenbalg: Tiefe 1, wird in Godot auf den Weg skaliert (Achse -x)
    g = Netz()
    ys, ye, zt = -2.05, .85, 2.42
    N = 9
    for i in range(N):
        for s, (u0, u1) in enumerate(((0, .5), (.5, 1))):
            xa, xb = -(i + u0) / N, -(i + u1) / N
            ra, rb = (0, .11) if s == 0 else (.11, 0)
            def ring(x, r):
                return [(x, ys - r, .07), (x, ys - r, zt + r - .25), (x, ys - r + .25, zt + r), (x, ye + r - .25, zt + r), (x, ye + r, zt + r - .25), (x, ye + r, .07)]
            A, Bb = ring(xa, ra), ring(xb, rb)
            for p in range(5):
                m = (np.array(A[p]) + np.array(A[p + 1])) / 2 - np.array([0, (ys + ye) / 2, 1.2])
                g.flat([A[p], A[p + 1], Bb[p + 1], Bb[p]], "balg", n=(0, m[1], m[2]))
                g.flat([A[p], A[p + 1], Bb[p + 1], Bb[p]], "balg", n=(0, -m[1], -m[2]))
    g.rbox((-.5, (ys + ye) / 2, .055), (1.0, ye - ys, .04), "riffelblech", .004, 1)
    H.B.put(f"balg_{n}", g, at(cab[0] + X0, cab[1], sill - .073), local=True)
    # Fahrwerk der Brücke; ht = Unterkante des Tunnels an dieser Stelle
    ht = sill + (F - sill) * 4.2 / Ld - .16
    l = Netz()
    l.rbox((0, 0, .75), (2.9, .5, .42), "flug_grau", .03, 3)
    for e in (-1, 1):
        l.rbox((e * 1.42, 0, (.9 + ht) / 2), (.24, .30, ht - .9), "flug_grau", .02)
        l.tube([(e * 1.42, 0, ht - .1), (e * 1.42, 0, ht + .5)], .08, "hydraulik", 16)
        for s in (-.32, .32):
            wheel(l, (e * .85 + s * .75, 0, .48), .48, .30)
    l.rbox((0, 0, ht - .14), (3.08, .34, .24), "flug_grau", .02)
    l.revolve([(.07, 0), (.07, .12), (.0005, .15)], "leucht_amber_klein", 16, "z", (0, -.35, .96))
    H.B.put(f"brueckenbein_{n}", l, at(*(np.array(cab) - d / Ld * 4.2), 0, yaw), local=True)
    H.extra.setdefault("bruecken", {})[str(n)] = dict(rot=[rx, ry, F], cab=[*cab, sill - .073], yaw=yaw, L=Ld, LA=LA, LB=LB)


def wheel(b, c, r, w, rim="felge"):
    """Rad mit Felge, Achse x."""
    h = w / 2
    b.revolve([(r * .60, -h * .92), (r * .80, -h), (r * .95, -h * .86), (r, -h * .55), (r, h * .55), (r * .95, h * .86), (r * .80, h), (r * .60, h * .92)], "reifen", 30, "x", c)
    for s in (-1, 1):
        P = [(r * .60, s * h * .92), (r * .56, s * h * .70), (r * .30, s * h * .55), (r * .26, s * h * .80), (.0005, s * h * .84)]
        b.revolve(P if s > 0 else [p for p in P[::-1]], rim, 30, "x", c)
        for i in range(8):
            a = TAU * i / 8
            b.revolve([(.0005, s * .012), (.018 * r / .4, s * .010), (.018 * r / .4, 0)][::1 if s < 0 else -1], "flug_metall", 6, "x", (c[0] + s * h * .60, c[1] + r * .42 * math.cos(a), c[2] + r * .42 * math.sin(a)))


# ---- Tower -------------------------------------------------------------------------------------------------------------------
def tower(H, x, y, top=32.0, strand=False):
    """strand: weißer Schaft mit farbigen Bändern statt Sichtbeton."""
    b = H.z("tower")
    n = 48
    beton = "strand_weiss" if strand else "sichtbeton"
    prof = [(3.5, 0), (3.1, 6)] + [(r_, 6 + (z_ - 6) * (top - 6.4) / 25.6) for r_, z_ in ((2.75, 14), (2.7, 22), (3.0, 27), (3.9, 30.2), (5.2, 31.6))]
    b.revolve(prof, beton, n, "z", (x, y, 0), -HALF + .30, -HALF + TAU - .30)
    b.revolve([p for p in prof if p[1] >= 6] , beton, 8, "z", (x, y, 0), -HALF - .30, -HALF + .30)
    b.revolve([(3.36, 2.6), (3.1, 6)], beton, 8, "z", (x, y, 0), -HALF - .30, -HALF + .30)
    for z in () if strand else range(4, 30, 4):                                            # Schalungsfugen
        r = np.interp(z, [p[1] for p in prof], [p[0] for p in prof])
        b.revolve([(r + .012, z - .03), (r - .03, z), (r + .012, z + .03)], "flug_dunkel", n, "z", (x, y, 0))
    if strand:                                                           # Farbbänder wie bei einem Leuchtturm
        for z0, z1, m in ((6.2, 8.2, "strand_tuerkis"), (10.2, 12.2, "strand_gelb"), (14.2, 16.2, "strand_koralle")):
            zz = [z0, (z0 + z1) / 2, z1]
            rr = [float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof])) + .02 for z in zz]
            b.revolve([(rr[0] - .03, z0)] + list(zip(rr, zz)) + [(rr[2] - .03, z1)], m, n, "z", (x, y, 0))
        b.revolve([(3.4, top - 1.0), (6.5, top - .72), None, (6.5, top - .72), (6.5, top - .60), None, (6.5, top - .60), (5.1, top - .60)], "holz_leim", n, "z", (x, y, 0))
        for k in range(40):                                              # Umgang mit Geländer
            a = TAU * k / 40
            b.tube([(x + 6.4 * math.cos(a), y + 6.4 * math.sin(a), top - .6), (x + 6.4 * math.cos(a), y + 6.4 * math.sin(a), top + .42)], .018, "flug_weiss", 6, False)
        for z in (top - .25, top + .08, top + .42):
            b.tube([(x + 6.4 * math.cos(a), y + 6.4 * math.sin(a), z) for a in np.linspace(0, TAU, 49)], .022 if z > top + .2 else .012, "messing_matt" if z > top + .2 else "flug_metall", 6, False)
    for k in range(int((top - 11) / 4.2)):                               # Lichtschlitze
        b.rbox((x + 2.86 - .03 * k, y, 6.5 + k * 4.2), (.30, .5, 2.6), "turmglas", .02)
    # Portal und Vorraum
    for e in (-1, 1):
        b.rbox((x + e * 1.02, y - 3.40, 1.35), (.24, .55, 2.7), "flug_weiss", .02)
        H.wand(x + e * 1.02 - .12, y - 3.7, 0, x + e * 1.02 + .12, y - 2.9, 2.7)
    b.rbox((x, y - 3.65, 2.76), (3.0, 1.5, .18), "flug_weiss", .03)
    text(b, "TOWER", "BebasNeue", .42, "schild_weiss", at(x, y - 3.46, 3.05), .03)
    b.rbox((x, y - 3.42, 3.18), (1.7, .06, .55), "flug_navy", .02)
    f = H.z("tower_innen")
    for z, m in ((0.0, "boden_terrazzo"), (top, "teppich_blau")):
        f.revolve([(5.15 if z else 3.45, z + .012), (.0005, z + .012)], m, n, "z", (x, y, 0))
    # Aufzugsschacht: Kabine 1,7 x 1,7 in der Mitte, Türen nach -y
    for z, name in ((0.0, "u"), (top, "o")):
        for e in (-1, 1):
            f.rbox((x + e * .95, y, z + 1.3), (.12, 1.9, 2.6), "flug_grau", .01)
            H.wand(x + e * .95 - .06, y - .95, z, x + e * .95 + .06, y + .95, z + 2.6)
            f.rbox((x + e * .74, y - .92, z + 1.3), (.42, .10, 2.6), "edelstahl", .01)
            H.wand(x + e * .74 - .21, y - .97, z, x + e * .74 + .21, y - .87, z + 2.6)
            H.B.put(f"lifttuer_{name}_{'l' if e < 0 else 'r'}", Netz().rbox((0, 0, 1.07), (.53, .035, 2.12), "edelstahl", .006), at(x + e * .265, y - .93, z + .01), local=True)
        f.rbox((x, y + .95, z + 1.3), (2.0, .12, 2.6), "flug_grau", .01)
        H.wand(x - 1, y + .89, z, x + 1, y + 1.01, z + 2.6)
        f.rbox((x, y - .92, z + 2.38), (1.08, .10, .46), "edelstahl", .01)
        f.rbox((x, y, z + 2.5), (1.8, 1.8, .06), "kabine_decke", .01)
        f.rbox((x, y, z + 2.46), (.9, .9, .02), "kabine_licht", .004)
        f.rbox((x, y + .87, z + 1.4), (1.5, .02, 1.0), "spiegel", .004)
        f.rbox((x, y, z + .02), (1.8, 1.8, .02), "gummiboden", .002, 1)
        f.tube([(x - .8, y + .82, z + .95), (x + .8, y + .82, z + .95)], .02, "flug_metall", 10)
        H.teil(f"lift_innen_{name}", Netz().rbox((0, 0, 0), (.02, .16, .26), "flug_dunkel", .006).revolve([(.026, 0), (.026, .010), (.0005, .012)], "leucht_blau", 16, "x", (-.012, 0, 0)), at(x + .875, y - .45, z + 1.15), art="knopf", weg=[0, 0, 0], text="Aufzug " + ("nach oben" if name == "u" else "nach unten"), aktion="lift:" + name, griff=[.12, .26, .36])
        H.teil(f"lift_ruf_{name}", Netz().rbox((0, 0, 0), (.12, .02, .20), "flug_dunkel", .006).revolve([(.026, 0), (.026, .010), (.0005, .012)], "leucht_blau", 16, "z", (0, 0, 0)), at(x + .72, y - .98, z + 1.15), art="knopf", weg=[0, 0, 0], text="Aufzug rufen", aktion="ruf:" + name, griff=[.26, .12, .30])
        H.lampe(x, y, z + 2.2, .8, 3.0)
    for k in range(20):                                                  # runde Wand unten als Kollision
        a = -HALF + .36 + (TAU - .72) * k / 19
        H.extra.setdefault("zylinder", [])
        H.wand(x + 3.35 * math.cos(a) - .32, y + 3.35 * math.sin(a) - .32, 0, x + 3.35 * math.cos(a) + .32, y + 3.35 * math.sin(a) + .32, 3)
    H.lampe(x, y - 2.1, 2.7, 1.0, 5)
    f.revolve([(3.3, 3.0), (.0005, 3.0)], "kabine_decke", 40, "z", (x, y, 0))
    # Kanzel
    m = 12
    P = lambda r, z, k: (x + r * math.cos(TAU * (k + .5) / m), y + r * math.sin(TAU * (k + .5) / m), z)
    g = H.z("tower_glas")
    for k in range(m):
        b.flat([P(5.2, top - .4, k), P(5.2, top - .4, k + 1), P(5.45, top + .75, k + 1), P(5.45, top + .75, k)], "flug_weiss", n=(math.cos(TAU * (k + 1) / m), math.sin(TAU * (k + 1) / m), 0))
        b.flat([P(5.1, top, k), P(5.1, top, k + 1), P(5.35, top + .75, k + 1), P(5.35, top + .75, k)], "flug_grau", n=(-math.cos(TAU * (k + 1) / m), -math.sin(TAU * (k + 1) / m), 0))
        b.flat([P(5.35, top + .75, k), P(5.35, top + .75, k + 1), P(5.45, top + .75, k + 1), P(5.45, top + .75, k)], "flug_metall", n=(0, 0, 1))
        g.flat([P(5.40, top + .75, k), P(5.40, top + .75, k + 1), P(6.15, top + 3.3, k + 1), P(6.15, top + 3.3, k)], "glas_halle", n=(math.cos(TAU * (k + 1) / m), math.sin(TAU * (k + 1) / m), 0))
        b.tube([P(5.40, top + .75, k), P(6.15, top + 3.3, k)], .045, "flug_weiss", 10)
        a = TAU * (k + 1) / m
        c = 5.2 * math.cos(TAU / m / 2)
        w = 2 * 5.3 * math.sin(TAU / m / 2)
        H.extra.setdefault("platten", []).append([x + c * math.cos(a), y + c * math.sin(a), top, w, .2, 3.4, a + HALF])
    b.revolve([(.0005, top - .02), (5.15, top - .02), None, (5.2, top - .45), (.0005, top - .45)][::-1], beton, n, "z", (x, y, 0))
    H.wand(x - 3.8, y - 3.8, top - .4, x + 3.8, y + 3.8, top)
    H.wand(x - 5.1, y - 2.2, top - .4, x + 5.1, y + 2.2, top)
    H.wand(x - 2.2, y - 5.1, top - .4, x + 2.2, y + 5.1, top)
    b.revolve([(.0005, top + 3.28), (6.0, top + 3.28)], "kabine_decke", m * 4, "z", (x, y, 0))
    b.revolve([(6.0, top + 3.28), (6.7, top + 3.36), (6.75, top + 3.50), (6.3, top + 3.75), (2.2, top + 4.2), (.0005, top + 4.25)], "strand_koralle" if strand else "flug_weiss", m * 4, "z", (x, y, 0))
    for r in (2.3, 4.3):
        for k in range(8):
            a = TAU * k / 8
            b.revolve([(.0005, top + 3.27), (.10, top + 3.27)], "kabine_licht", 14, "z", (x + r * math.cos(a), y + r * math.sin(a), 0))
    H.lampe(x + 2.5, y + 2.5, top + 2.9, .5, 6)
    H.lampe(x - 2.5, y + 2.5, top + 2.9, .5, 6)
    # Lotsenpulte im Halbkreis zum Vorfeld (+y)
    t = H.z("tower_pult")
    for k in range(5):
        a = HALF + (k - 2) * .50
        T = at(x + 4.05 * math.cos(a), y + 4.05 * math.sin(a), top, a - HALF)
        q = Netz()
        q.rbox((0, .10, .73), (1.95, .85, .04), "eiche", .008)
        q.rbox((0, .42, .37), (1.90, .10, .70), "flug_dunkel", .01)
        for e in (-.9, .9):
            q.rbox((e, .10, .36), (.05, .7, .70), "flug_grau", .01)
        q.rbox((-.35, -.10, .765), (.44, .16, .02), "flug_dunkel", .006)
        q.revolve([(.03, 0), (.025, .02), (.006, .03), (.006, .20), (.012, .24), (.0005, .25)], "flug_dunkel", 12, "z", (.45, .05, .75))
        t.add(q, T)
        p = T @ np.array([-.42, .30, 1.06, 1])
        H.schirm(f"tower_{k}_a", *p[:3], .80, .50, a - HALF, -.12, zone="tower_pult")
        p = T @ np.array([.48, .30, 1.06, 1])
        H.schirm(f"tower_{k}_b", *p[:3], .80, .50, a - HALF, -.12, zone="tower_pult")
        p = T @ np.array([0, -.62, 0, 1])
        H.ding("metal_stool_02", p[0], p[1], top, math.degrees(a))
        P4 = [T @ np.array([sx * .95, sy, 0, 1]) for sx in (-1, 1) for sy in (-.3, .5)]
        H.extra.setdefault("platten", []).append([*(T @ np.array([0, .12, 0, 1]))[:2], top, 1.95, .84, .76, a - HALF])
    for i, (txt, act) in enumerate((("Startbahnlicht", "licht:bahn"), ("Rollweglicht", "licht:rollweg"), ("Vorfeldmasten", "licht:vorfeld"))):
        a = HALF + .02
        T = at(x + 4.05 * math.cos(a), y + 4.05 * math.sin(a), top, a - HALF) @ at(.14 + i * .10, -.18, .752)
        t.add(Netz().rbox((0, 0, .012), (.085, .12, .024), "flug_metall", .005), T)
        H.teil(f"schalter_{i}", Netz().rbox((0, 0, .024), (.018, .03, .05), "schalter_rot", .006), T @ at(0, 0, .02, 0, .45), art="dreh", achse="x", grad=-50, text=txt, aktion=act, griff=[.09, .13, .14])
    # Radar auf dem Dach
    b.revolve([(.55, top + 4.0), (.45, top + 5.4), (.25, top + 5.5)], "flug_grau", 24, "z", (x, y, 0))
    r = Netz()
    for k in range(9):
        z = -.55 + k * .1375
        r.tube([(-2.6, -.55 * (1 - (z / .8) ** 2) + .35, z), (0, .0 - .55 * (1 - (z / .8) ** 2) + .62, z), (2.6, -.55 * (1 - (z / .8) ** 2) + .35, z)], .018, "licht_rot_matt", 6)
    for k in np.linspace(-2.6, 2.6, 15):
        c = .27 * (1 - (k / 2.6) ** 2)
        r.tube([(k, .35 + c - .55 * (1 - (z / .8) ** 2), z) for z in np.linspace(-.55, .55, 7)], .018, "licht_rot_matt", 6)
    r.tube([(0, .15, -.7), (0, -.6, -.15), (0, -.9, 0)], .05, "flug_grau", 10)
    r.rbox((0, -.9, 0), (.35, .16, .2), "flug_dunkel", .03)
    r.revolve([(.16, -.85), (.14, -.5)], "flug_grau", 16, "z")
    for e in (-1.2, 0, 1.2):
        r.tube([(0, .05, -.7), (e, .30, -.2)], .035, "flug_grau", 8)
    H.B.put("radar", r, at(x, y, top + 6.35), local=True)
    b.tube([(x + 3.5, y, top + 3.9), (x + 3.5, y, top + 9.0)], [.05, .02], "flug_metall", 8)
    b.tube([(x - 3.5, y + .6, top + 3.9), (x - 3.5, y + .6, top + 7.4)], [.05, .02], "flug_metall", 8)
    b.revolve([(.06, 0), (.07, .08), (.05, .14), (.0005, .16)], "licht_rot", 14, "z", (x + 3.5, y, top + 9.0))


# ---- Hangar -----------------------------------------------------------------------------------------------------------------
def hangar(H, x0, x1, y0, y1):
    """Tonnendach auf Fachwerkbindern, Schiebetore nach +y."""
    b = H.z("hangar")
    W, D_ = x1 - x0, y1 - y0
    he, rise = 9.0, 6.0
    cx = (x0 + x1) / 2
    zr = lambda x: he + rise * (1 - ((x - cx) / (W / 2)) ** 2)
    xs = np.linspace(x0 - .6, x1 + .6, 41)
    for up in (True, False):
        P = np.array([[(x, y, zr(np.clip(x, x0, x1)) + (.25 if up else .0)) for y in (y0 - .4, y1 + .8)] for x in xs])
        t = Netz().grid(P, "x")
        b.grid(P, "trapezblech" if up else "decke_metall", flip=(np.concatenate(t.N)[0][2] > 0) != up)
    for x in np.arange(x0 - .3, x1 + .5, .9):
        b.tube([(x, y0 - .4, zr(np.clip(x, x0, x1)) + .28), (x, y1 + .8, zr(np.clip(x, x0, x1)) + .28)], .035, "trapezblech", 4, False)
    for y in np.arange(y0 + 1, y1, 7.2):                                 # Binder
        up = [(x, y, zr(x) - .12) for x in np.linspace(x0 + .3, x1 - .3, 17)]
        lo = [(x, y, zr(x) - 1.5) for x in np.linspace(x0 + .3, x1 - .3, 17)]
        b.tube(up, .09, "flug_weiss", 8)
        b.tube(lo, .08, "flug_weiss", 8)
        for i in range(16):
            b.tube([lo[i], up[i + 1]] if i % 2 else [up[i], lo[i + 1]], .045, "flug_weiss", 6, False)
        for e in (x0 + .3, x1 - .3):
            b.rbox((e, y, he / 2), (.35, .35, he), "flug_weiss", .02)
            H.wand(e - .18, y - .18, 0, e + .18, y + .18, 4)
    for sx, x in ((-1, x0), (1, x1)):
        b.rbox((x, (y0 + y1) / 2, 1.2), (.25, D_, 2.4), "sichtbeton", .02)
        for y in np.arange(y0, y1 - .1, 1.2):
            b.rbox((x, y + .6, 5.7), (.16, 1.18, 6.6), "trapezblech", .03)
        b.rbox((x, (y0 + y1) / 2, 5.7), (.08, D_, 6.6), "trapezblech", .005, 1)
        H.wand(x - .13, y0, 0, x + .13, y1, he)
    b.rbox((cx, y0, 1.2), (W, .25, 2.4), "sichtbeton", .02)
    H.wand(x0, y0 - .13, 0, x1, y0 + .13, he)
    n = int(W / 1.2)
    for i in range(n):
        a = x0 + (i + .5) * W / n
        zt = zr(a) + .1
        win = 6 <= i < n - 6
        b.rbox((a, y0, (2.4 + (4.4 if win else zt)) / 2), (W / n + .01, .08, (4.4 if win else zt) - 2.4), "trapezblech", .003, 1)
        if win:
            b.rbox((a, y0, (7.6 + zt) / 2), (W / n + .01, .08, zt - 7.6), "trapezblech", .003, 1)
        b.rbox((a, y0, (2.4 + (4.4 if win else zt)) / 2), (W / n - .02, .16, (4.4 if win else zt) - 2.4), "trapezblech", .03)
        if win:
            H.z("hangar_glas").flat([(a - W / n / 2, y0, 4.4), (a + W / n / 2, y0, 4.4), (a + W / n / 2, y0, 7.6), (a - W / n / 2, y0, 7.6)], "glas_halle", n=(0, -1, 0))
            b.rbox((a - W / n / 2, y0, 6.0), (.06, .12, 3.2), "flug_weiss", .008)
            b.rbox((a, y0, (7.6 + zt) / 2), (W / n - .02, .16, zt - 7.6), "trapezblech", .03)
    # Sturz und Tore
    ht = 8.4
    m = 60
    for i in range(m):
        a, c = x0 + i * W / m, x0 + (i + 1) * W / m
        for yy, nn in ((y1 + .10, 1), (y1 - .10, -1)):
            b.flat([(a, yy, ht), (c, yy, ht), (c, yy, zr(c) + .1), (a, yy, zr(a) + .1)], "trapezblech", n=(0, nn, 0))
    b.rbox((cx, y1 + .4, ht + .10), (W + .4, 1.1, .35), "flug_grau", .02)
    text(b, "HANGAR 1", "BebasNeue", 2.6, "schild_weiss", at(cx, y1 + .13, ht + 1.7, math.pi), .05)
    b.rbox((cx, y1 + .115, ht + 2.6), (12.5, .02, 3.4), "flug_navy", .01)
    lw = W / 6
    for i in range(6):
        q = Netz()
        q.rbox((0, 0, .9), (lw + .1, .12, 1.8), "trapezblech_blau", .02)
        for k in range(int(lw / .6)):
            q.rbox((-lw / 2 + .3 + k * .6, 0, (1.8 + 3.4) / 2 + 2.9 + .55), (.56, .10, 5.0), "trapezblech_blau", .03)
        q.flat([(-lw / 2, 0, 1.8), (lw / 2, 0, 1.8), (lw / 2, 0, 3.6), (-lw / 2, 0, 3.6)], "glas_halle", n=(0, 1, 0))
        for k in range(6):
            q.rbox((-lw / 2 + k * lw / 5, 0, 2.7), (.06, .12, 1.8), "flug_weiss", .008)
        q.rbox((0, 0, .04), (lw, .16, .08), "flug_dunkel", .01)
        lane_ = i % 3
        x = x0 + (i + .5) * lw
        goal = x0 + lw / 2 if i < 3 else x1 - lw / 2
        H.teil(f"tor_{i}", q, at(x, y1 + .22 + (lane_ if i < 3 else 2 - lane_) * .22, 0), art="tor", weg=[goal - x, 0, 0], gruppe="hangar", text="")
    b.rbox((cx, y1 + .45, .005), (W, .8, .02), "flug_metall", .003, 1)
    for x, yy, r in ((x1 - 1.0, y1 - .2, 0), (x1 + .6, y1 + .1, math.pi)):
        T = at(x, yy, 1.25, r)
        b.add(Netz().rbox((0, .0, 0), (.24, .10, .40), "lack_gelb", .015), T)
    H.teil("hangarknopf_0", Netz().rbox((0, 0, 0), (.07, .03, .07), "leucht_gruen_klein", .01), at(x1 - 1.0, y1 - .26, 1.30), art="knopf", weg=[0, .01, 0], text="Hangartor", aktion="hangar", griff=[.30, .20, .50])
    H.teil("hangarknopf_1", Netz().rbox((0, 0, 0), (.07, .03, .07), "leucht_gruen_klein", .01), at(x1 + .6, y1 + .16, 1.30), art="knopf", weg=[0, -.01, 0], text="Hangartor", aktion="hangar", griff=[.30, .20, .50])
    b.tube([(x1 + .6, y1 + .1, 0), (x1 + .6, y1 + .1, 1.1)], .04, "flug_metall", 10)
    f = H.z("hangar_boden")
    f.flat([(x0, y0, .008), (x1, y0, .008), (x1, y1 + .2, .008), (x0, y1 + .2, .008)], "epoxid", n=(0, 0, 1))
    for x in (cx - 9, cx + 9):
        f.flat([(x - .08, y0 + 3, .012), (x + .08, y0 + 3, .012), (x + .08, y1, .012), (x - .08, y1, .012)], "lack_gelb", n=(0, 0, 1))
    # Hängeleuchten
    for x in np.linspace(x0 + 8, x1 - 8, 5):
        for y in (y0 + 9, (y0 + y1) / 2, y1 - 9):
            z = zr(x) - 2.0
            b.revolve([(.06, z + .5), (.10, z + .3), (.34, z), (.32, z - .02), (.0005, z + .02)], "flug_grau", 24, "z", (x, y, 0))
            b.revolve([(.0005, z + .012), (.30, z + .012)], "kabine_licht", 20, "z", (x, y, 0))
            b.tube([(x, y, z + .5), (x, y, zr(x))], .012, "flug_metall", 6, False)
            H.lampe(x, y, z - .3, 7.0, 22)
    # Werkstatt an der Rückwand
    for i in range(4):
        x = x0 + 6 + i * 5
        counter(H, "hangar", x, y0 + 1.0, 0, math.pi, 3.4, .8, .92, "flug_navy", "edelstahl")
        H.ding(("bench_vice_01", "metal_toolbox", "vintage_hand_drill", "metal_toolbox")[i], x - .8, y0 + .95, .945, i * 30)
        H.ding(("screwdrivers_02", "industrial_wall_lamp", "spray_paint_bottles", "clipboard")[i] if i != 1 else "drill_press_01", x + .8, y0 + .95, .945 if i != 1 else .945, 180)
    H.ding("steel_frame_shelves_01", x0 + .75, y0 + 8, 0, 90, scale=.1)
    H.ding("steel_frame_shelves_01", x0 + .75, y0 + 11, 0, 90, scale=.1)
    H.ding("metal_tool_chest", x0 + 27, y0 + 1.2, 0, 180)
    H.ding("wooden_ladder", x0 + 31, y0 + .6, 0, 0)
    for i in range(4):
        H.ding("metal_jerrycan", x1 - 3 - i * .5, y0 + .8, 0, i * 20)
    H.ding("korean_fire_extinguisher_01", x1 - .5, y1 - 3, 0, -90)
    H.ding("wooden_crate_02", x1 - 4, y0 + 3, 0, 12)
    H.ding("wooden_crate_01", x1 - 5.5, y0 + 2.6, 0, -8)
    # Wartungsbühne
    p = Netz()
    for i in range(6):
        p.rbox((0, -1.5 + i * .28, .25 + i * .25), (1.1, .30, .04), "riffelblech", .006)
    p.rbox((0, .95, 1.70), (1.3, 1.9, .06), "riffelblech", .01)
    for e in (-.6, .6):
        p.tube([(e, -1.65, .1), (e, .0, 1.67)], .035, "lack_gelb", 8)
        p.tube([(e, -1.6, 1.05), (e, .05, 2.65), (e, 1.85, 2.65), (e, 1.85, 1.7)], .022, "lack_gelb", 8)
        for y in (.1, 1.8):
            p.tube([(e, y, .1), (e, y, 1.7)], .035, "lack_gelb", 8)
            p.revolve([(.0005, -.03), (.09, -.028), (.09, .028), (.0005, .03)], "reifen", 16, "x", (e, y, .09))
        p.tube([(e, .1, .3), (e, 1.8, 1.5)], .02, "lack_gelb", 6)
    p.tube([(-.6, 1.85, 2.65), (.6, 1.85, 2.65)], .022, "lack_gelb", 8)
    b.add(p, at(cx + 15.0, y0 + 18, 0, HALF))
    H.wand(cx + 5.6, y0 + 17.3, 0, cx + 7.6, y0 + 18.7, 1.7)


def firestation(H, x0, x1, y0, y1):
    b = H.z("wache")
    h = 6.0
    bays = 3
    w = (x1 - x0) / bays
    for (a, c, p, q) in ((x0, y0, x1, y0), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        b.rbox(((a + p) / 2, (c + q) / 2, h / 2), (max(abs(p - a), .3), max(abs(q - c), .3), h), "klinker_rot", .01, 1)
        H.wand(min(a, p) - .15, min(c, q) - .15, 0, max(a, p) + .15, max(c, q) + .15, h)
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, h + .2), (x1 - x0 + .8, y1 - y0 + .8, .4), "flug_weiss", .03)
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, h - .02), (x1 - x0, y1 - y0, .04), "kabine_decke", .01)
    b.rbox(((x0 + x1) / 2, y1, 5.4), (x1 - x0, .3, 1.2), "klinker_rot", .01, 1)
    H.wand(x0, y1 - .15, 4.6, x1, y1 + .15, h)
    for i in range(bays + 1):
        c = min(max(x0 + i * w, x0 + .3), x1 - .3)
        b.rbox((c, y1, 2.4), (.6, .34, 4.8), "klinker_rot", .01, 1)
        H.wand(c - .3, y1 - .17, 0, c + .3, y1 + .17, 4.8)
    text(b, "FEUERWEHR  POMPIERS", "BebasNeue", .85, "schild_weiss", at((x0 + x1) / 2, y1 + .16, 5.1, math.pi), .04)
    H.z("hangar_boden").flat([(x0, y0, .008), (x1, y0, .008), (x1, y1 + .2, .008), (x0, y1 + .2, .008)], "epoxid", n=(0, 0, 1))
    for i in range(bays):
        cx = x0 + (i + .5) * w
        for g in range(3):                                              # Teleskoptor: drei Felder fahren hinter den Sturz
            q = Netz()
            for k in range(3 * g, 3 * g + 3):
                zz = (k - 3 * g) * .5
                if k in (3, 4):
                    q.rbox((0, 0, .26 + zz), (w - .62, .03, .48), "glas_halle", .004, 1)
                    for e in np.linspace(-(w - .62) / 2, (w - .62) / 2, 6):
                        q.rbox((e, 0, .26 + zz), (.05, .06, .5), "feuerrot", .006)
                    q.rbox((0, 0, .02 + zz), (w - .6, .06, .05), "feuerrot", .006)
                else:
                    q.rbox((0, 0, .26 + zz), (w - .6, .07, .48), "feuerrot", .015)
            H.teil(f"wachtor_{i}_{g}", q, at(cx, y1 - .24 - (2 - g) * .09, g * 1.52), art="tor", weg=[0, 0, 4.66 - g * 1.52], gruppe=f"wache{i}", text="")
        for yy, s in ((y1 + .19, 1), (y1 - .19, -1)):
            H.teil(f"wachknopf_{i}_{'a' if s > 0 else 'i'}", Netz().rbox((0, 0, 0), (.14, .05, .20), "flug_dunkel", .01).rbox((0, s * .03, .03), (.05, .02, .05), "leucht_gruen_klein", .008), at(cx + w / 2 - (.0 if i < 2 else .3), yy, 1.3), art="knopf", weg=[0, -.006 * s, 0], text="Tor", aktion=f"wache{i}", griff=[.30, .22, .40])
        H.lampe(cx, (y0 + y1) / 2 + 2, 5.4, 1.8, 10)
        H.lampe(cx, (y0 + y1) / 2 - 4, 5.4, 1.8, 10)
        for y in ((y0 + y1) / 2 + 2, (y0 + y1) / 2 - 4):
            b.rbox((cx, y, h - .08), (1.5, .2, .06), "kabine_licht", .01)
    for i in range(8):                                                   # Spinde mit Einsatzkleidung
        x = x0 + 1.2 + i * .75
        b.rbox((x, y0 + .45, 1.0), (.70, .50, 2.0), "flug_grau", .01)
        b.rbox((x, y0 + .72, 1.0), (.62, .02, 1.84), "feuerrot", .006)
        b.rbox((x + .22, y0 + .74, 1.05), (.03, .03, .14), "flug_metall", .006)
    H.wand(x0 + .8, y0, 0, x0 + 7, y0 + .75, 2)


# ---- Fahrzeuge ------------------------------------------------------------------------------------------------------------------
def hull(b, prof, w, mat, e=.05, slope=.0, zs=1.2):
    """Karosserie: Seitenprofil (y, z) mit gerundeten Kanten; oberhalb von zs um slope eingezogen."""
    P = np.array(prof, float)
    c = P.mean(0)
    def ring(x, k):
        out = []
        for y, z in P:
            d = np.array([y, z]) - c
            L = np.hypot(*d)
            q = c + d * (1 - k / max(L, .01))
            out.append(q)
        return out
    rows = []
    for s in (-1, 1):
        part = []
        for t in np.linspace(0, HALF, 4):
            R = ring(0, e * (1 - math.sin(t)))
            part.append([(s * (w / 2 - e * (1 - math.cos(t)) - max(0, z - zs) * slope), y, z) for y, z in R])
        rows += part if s < 0 else part[::-1]
    b.loft(rows, mat, True, True)
    return b


def fz_common(b, w, y, z, front=True):
    m = "lampe_klar" if front else "licht_rot_matt"
    s = 1 if front else -1
    for e in (-1, 1):
        b.rbox((e * (w / 2 - .24), y, z), (.30, .06, .16), "flug_dunkel", .02)
        b.rbox((e * (w / 2 - .24), y + s * .025, z), (.25, .03, .11), m, .02)


def beacon(b, x, y, z):
    b.revolve([(.08, z), (.08, z + .03), None, (.065, z + .03), (.065, z + .11), (.05, z + .14), (.0005, z + .145)], "leucht_amber_klein", 18, "z", (x, y, 0))


def fz_cab(b, w, y0, y1, z0, z1, mat, rake=.28, glas_z=None):
    """Fahrerhaus mit Scheiben ringsum; innen Sitz, Lenkrad, Armaturen."""
    gz = glas_z or z0 + (z1 - z0) * .46
    r = .0
    hull(b, [(y0, z0), (y1, z0), (y1 + .02, gz), (y0, gz)], w, mat, .06)
    top = [(y0 + .02, z1 - .10), (y1 - rake, z1 - .10), (y1 - rake - .05, z1), (y0 + .08, z1)]
    hull(b, top, w - .10, mat, .05)
    A = [(-w / 2 + .05, y1 - .01, gz), (w / 2 - .05, y1 - .01, gz), (w / 2 - .09, y1 - rake, z1 - .08), (-w / 2 + .09, y1 - rake, z1 - .08)]
    b.flat(A, "glas_kabine", n=(0, 1, .2))
    for s in (-1, 1):
        b.flat([(s * (w / 2 - .035), y0 + .05, gz), (s * (w / 2 - .035), y1 - .03, gz), (s * (w / 2 - .075), y1 - rake, z1 - .08), (s * (w / 2 - .075), y0 + .05, z1 - .08)], "glas_kabine", n=(s, 0, 0))
        b.tube([A[1 if s > 0 else 0], A[2 if s > 0 else 3]], .035, mat, 8)
        b.rbox((s * (w / 2 - .055), y0 + .06, (gz + z1) / 2), (.07, .12, z1 - gz), mat, .015)
        b.rbox((s * (w / 2 + .002), (y0 + y1) / 2 + .02, (z0 + gz) / 2 + .02), (.012, (y1 - y0) * .72, (gz - z0) * .86), mat, .004)
        b.rbox((s * (w / 2 + .02), y0 + .22, gz - .10), (.03, .14, .03), "flug_dunkel", .008)
        b.tube([(s * (w / 2 - .02), y1 - .08, gz + .10), (s * (w / 2 + .22), y1 + .02, gz + .16)], .014, "flug_dunkel", 8)
        b.rbox((s * (w / 2 + .24), y1 + .02, gz + .30), (.18, .07, .34), "flug_dunkel", .025)
    b.flat([(-w / 2 + .08, y0 + .02, gz), (w / 2 - .08, y0 + .02, gz), (w / 2 - .08, y0 + .04, z1 - .08), (-w / 2 + .08, y0 + .04, z1 - .08)], "glas_kabine", n=(0, -1, 0))
    b.rbox((0, y1 - .24, gz + .04), (w - .16, .42, .10), "cockpit_schwarz", .03)
    sx = -w * .24
    for s in (sx, -sx):
        b.rbox((s, y0 + .52, gz - .16), (.50, .50, .16), "sitz_pilot", .05, 3)
        b.rbox((s, y0 + .27, gz + .22), (.48, .14, .70), "sitz_pilot", .05, 3)
    T = at(sx, y1 - .50, gz + .12, 0, .55)
    b.add(Netz().tube([(.19 * math.cos(a), .19 * math.sin(a), 0) for a in np.linspace(0, TAU, 25)], .016, "cockpit_schwarz", 8, False).tube([(-.18, 0, 0), (.18, 0, 0)], .013, "cockpit_schwarz", 6).tube([(0, 0, 0), (0, 0, -.30)], .025, "cockpit_schwarz", 8), T)
    return [sx, y0 + .42, gz + .62]


def fender(b, y, r, w, mat, e=.10):
    for s in (-1, 1):
        a = np.linspace(-.15, math.pi + .15, 15)
        P = np.array([[(s * (w / 2 + dx), y + r * math.cos(t), r * .92 + r * math.sin(t)) for t in a] for dx in (-e * 2.6, .02)])
        t = Netz().grid(P, "x")
        n = np.concatenate(t.N)[7]
        for f in (bool(n[2] < 0), bool(n[2] > 0)):
            b.grid(P, mat, flip=f)


def vehicles(out):
    H = Bau("fahrzeuge")
    info = {}

    def car(name, b, seat, size, ys, r, w, tr, titel, vmax, lenk, twin=(), extra=None):
        H.B.put(name, b, at(0, 0, 0), local=True)
        parent = bpy.data.objects[name]
        for i, y in enumerate(ys):
            for s in (-1, 1):
                q = Netz()
                wheel(q, (0, 0, 0), r, tr)
                if i in twin:
                    wheel(q, (-s * (tr + .04), 0, 0), r, tr)
                H.B.put(f"rad_{name}_{i}_{'l' if s < 0 else 'r'}", q, at(s * (w / 2 - tr / 2), y, r), parent, local=True)
        info[name] = dict(sitz=seat, mass=size, achsen=[[y, r] for y in ys], titel=titel, vmax=vmax, lenk=lenk, **(extra or {}))

    # Flugzeugschlepper: flach, hinten offener Aufnahmeschacht fürs Bugrad
    b = Netz()
    q = Netz()
    hull(q, [(-3.6, .34), (3.3, .34), (3.3, .95), (3.0, 1.15), (-3.1, 1.15), (-3.6, .80)], .98, "schlepper_gelb", .06)
    for e in (-1, 1):
        b.add(q, at(e * 1.01, 0, 0))
    hull(b, [(-1.2, .36), (3.28, .36), (3.28, .95), (2.98, 1.14), (-1.2, 1.14)], 1.3, "schlepper_gelb", .06)
    b.rbox((0, -2.3, .30), (1.04, 1.8, .06), "flug_dunkel", .01)
    b.rbox((0, -1.32, .62), (1.0, .14, .60), "flug_dunkel", .02)
    for e in (-1, 1):
        b.tube([(e * .46, -1.4, .45), (e * .40, -2.9, .40)], .07, "hydraulik", 12)
        b.rbox((e * 1.01, -1.6, 1.16), (.80, 2.9, .03), "riffelblech", .006)
        for k in range(8):
            b.rbox((e * 1.503, -2.9 + k * .72, .70), (.006, .22, .30), "flug_dunkel" if k % 2 else "schlepper_gelb", .002, 1, at(0, 0, 0))
    b.rbox((0, .4, 1.17), (1.3, 1.6, .06), "riffelblech", .01)
    for k in range(9):
        b.rbox((0, .95 - k * .11, 1.21), (1.1, .05, .02), "flug_dunkel", .004)
    seat = fz_cab(b, 1.25, 1.75, 3.10, 1.05, 2.15, "schlepper_gelb", .30, 1.36)
    fz_common(b, 2.7, 3.31, .74)
    fz_common(b, 2.9, -3.60, .62, False)
    beacon(b, 0, 2.1, 2.15)
    text(b, "TOW 1", "BebasNeue", .34, "flug_dunkel", at(1.512, 1.9, .60, HALF), .004)
    text(b, "TOW 1", "BebasNeue", .34, "flug_dunkel", at(-1.512, 1.9, .60, -HALF), .004)
    fender(b, 2.25, .60, 3.0, "flug_dunkel")
    fender(b, -2.3, .60, 3.0, "flug_dunkel")
    car("schlepper", b, seat, [3.0, 6.9, 1.2], [2.25, -2.3], .50, 2.98, .34, "Flugzeugschlepper", 8.5, 3.2)
    # Tankwagen
    b = Netz()
    b.rbox((0, -1.0, .80), (.95, 8.4, .22), "flug_dunkel", .02)
    seat = fz_cab(b, 2.40, 3.05, 5.05, .62, 2.75, "flug_weiss", .22, 1.62)
    hull(b, [(5.0, .42), (5.18, .46), (5.18, .92), (5.0, .98)], 2.40, "flug_dunkel", .04)
    fz_common(b, 2.4, 5.17, .74)
    ell = lambda y, k: [(1.18 * k * math.cos(a), y, 1.92 + .92 * k * math.sin(a)) for a in np.linspace(0, TAU, 45)[:-1]]
    b.loft([ell(y, k) for y, k in ((-5.18, .55), (-5.10, .82), (-4.95, .96), (-4.75, 1), (2.45, 1), (2.65, .96), (2.80, .82), (2.88, .55))], "flug_weiss", True, True)
    b.loft([[(p[0] * 1.004, p[1], (p[2] - 1.92) * 1.004 + 1.92) for p in ell(y, 1)] for y in (-1.8, -.6)], "flug_gruen", False, False)
    for y in (-3.6, -1.2, 1.2):
        b.revolve([(.34, 2.80), (.34, 2.92), (.30, 2.95), (.0005, 2.95)], "flug_metall", 28, "z", (0, y, 0))
    b.rbox((0, -1.2, 2.84), (.55, 6.9, .03), "riffelblech", .006)
    for e in (-1, 1):
        b.tube([(e * .55, -4.6, 2.72), (e * .55, -4.6, 3.05), (e * .55, 2.3, 3.05), (e * .55, 2.3, 2.72)], .018, "flug_metall", 8)
        b.rbox((e * 1.02, .9, .72), (.40, 2.3, .62), "flug_grau", .02)
        text(b, "JET A-1", "BebasNeue", .55, "flug_dunkel", at(e * 1.19, .8, 1.70, e * HALF), .012)
        icon3(b, at(e * 1.188, -3.3, 1.92, e * HALF), .8, "flug_gruen")
    b.rbox((0, -5.05, .95), (2.2, .30, .60), "flug_metall", .02)
    for k in range(6):
        b.tube([(-.24, -5.24, .55 + k * .36), (.24, -5.24, .55 + k * .36)], .016, "flug_metall", 8)
    for e in (-.24, .24):
        b.tube([(e, -5.24, .45), (e, -5.24, 2.5), (e, -5.0, 2.85)], .018, "flug_metall", 8)
    b.revolve([(.20, -.22), (.34, -.20), (.34, -.17), (.24, -.15), (.24, .15), (.34, .17), (.34, .20), (.20, .22)], "schlauch", 26, "x", (-.80, -5.02, 1.55))
    fz_common(b, 2.3, -5.21, .72, False)
    beacon(b, 0, 3.6, 2.75)
    fender(b, 4.0, .60, 2.44, "flug_dunkel")
    fender(b, -3.7, .60, 2.44, "flug_dunkel")
    fender(b, -2.45, .60, 2.44, "flug_dunkel")
    car("tankwagen", b, seat, [2.44, 10.4, 2.8], [4.0, -2.45, -3.7], .50, 2.44, .28, "Tankwagen", 14, 5.8, (1, 2))
    # Gepäckschlepper
    b = Netz()
    hull(b, [(-1.45, .30), (1.45, .30), (1.50, .80), (1.35, 1.02), (.35, 1.08), (.25, .62), (-.55, .62), (-.65, 1.02), (-1.45, .98)], 1.30, "flug_navy", .05)
    b.rbox((0, .72, 1.09), (.9, .55, .03), "flug_dunkel", .008)
    for k in range(6):
        b.rbox((0, 1.475, .50 + k * .06), (.80, .02, .03), "flug_dunkel", .004)
    b.rbox((-.28, -.42, .74), (.46, .44, .14), "sitz_pilot", .04, 3)
    b.rbox((-.28, -.64, 1.04), (.46, .12, .55), "sitz_pilot", .04, 3)
    b.rbox((.28, -.42, .74), (.46, .44, .14), "sitz_pilot", .04, 3)
    b.rbox((.28, -.64, 1.04), (.46, .12, .55), "sitz_pilot", .04, 3)
    b.add(Netz().tube([(.17 * math.cos(a), .17 * math.sin(a), 0) for a in np.linspace(0, TAU, 25)], .015, "cockpit_schwarz", 8, False).tube([(-.16, 0, 0), (.16, 0, 0)], .012, "cockpit_schwarz", 6).tube([(0, 0, 0), (0, 0, -.38)], .022, "cockpit_schwarz", 8), at(-.28, .12, 1.12, 0, .5))
    for e in (-1, 1):
        for y in (-.80, .38):
            b.tube([(e * .58, y, .98), (e * .56, y - .02, 1.98)], .025, "flug_dunkel", 8)
    b.rbox((0, -.22, 2.0), (1.32, 1.50, .06), "flug_weiss", .025, 3)
    b.flat([(-.54, .39, 1.12), (.54, .39, 1.12), (.53, .37, 1.95), (-.53, .37, 1.95)], "glas_kabine", n=(0, 1, 0))
    b.rbox((0, -1.52, .42), (.16, .16, .10), "flug_metall", .02)
    fz_common(b, 1.35, 1.50, .74)
    fz_common(b, 1.35, -1.47, .74, False)
    beacon(b, .4, -.6, 2.03)
    car("gepaeckschlepper", b, [-.28, -.38, 1.55], [1.3, 3.0, 1.05], [.95, -.98], .33, 1.34, .22, "Gepäckschlepper", 8.0, 1.9)
    # Gepäckwagen (Anhänger)
    b = Netz()
    b.rbox((0, 0, .55), (1.50, 3.0, .09), "flug_grau", .015)
    b.rbox((0, 0, 1.86), (1.56, 3.06, .05), "flug_navy", .02)
    for e in (-1, 1):
        for y in (-1.44, 0, 1.44):
            b.rbox((e * .72, y, 1.2), (.05, .05, 1.3), "flug_metall", .008)
        b.rbox((0, e * 1.47, 1.2), (1.42, .03, 1.26), "flug_grau", .008)
        b.tube([(e * .74, -1.44, 1.0), (e * .74, 1.44, 1.0)], .015, "flug_metall", 8)
    b.tube([(0, 1.5, .48), (0, 2.25, .42)], .03, "flug_metall", 10)
    b.revolve([(.05, -.02), (.08, 0), (.05, .02)], "flug_metall", 16, "z", (0, 2.30, .42))
    r = random.Random(8)
    kinds = [lambda: suitcase(mat="koffer_blau"), lambda: suitcase(.42, .25, .58, "koffer_rot"), lambda: suitcase(.50, .30, .74, "flug_metall"), lambda: suitcase(.40, .24, .55, "koffer_gelb"), duffel, lambda: duffel("stoff_blau")]
    nets = [k() for k in kinds]
    for i in range(6):
        for s, x in enumerate((-.36, .34)):
            k = (i * 2 + s * 3 + 1) % 6
            y = -1.20 + i * .47
            T = at(x, y, .60, r.uniform(-.1, .1) + HALF * (k > 3))
            b.add(nets[k], T)
    car("anhaenger", b, [0, 0, 1], [1.5, 3.0, 1.9], [1.0, -1.0], .23, 1.30, .14, "Gepäckwagen", 0, 2)
    # Förderbandwagen
    b = Netz()
    hull(b, [(-3.0, .34), (2.9, .34), (2.95, .78), (2.75, .88), (-3.0, .84)], 1.9, "schlepper_gelb", .05)
    b.rbox((-.62, .2, 1.05), (.55, .5, .14), "sitz_pilot", .04, 3)
    b.rbox((-.62, -.05, 1.34), (.55, .12, .55), "sitz_pilot", .04, 3)
    b.rbox((-.62, 1.15, 1.10), (.66, .30, .50), "flug_dunkel", .03)
    b.add(Netz().tube([(.17 * math.cos(a), .17 * math.sin(a), 0) for a in np.linspace(0, TAU, 25)], .015, "cockpit_schwarz", 8, False).tube([(0, 0, 0), (0, 0, -.25)], .022, "cockpit_schwarz", 8), at(-.62, .85, 1.42, 0, .5))
    T = at(.38, -3.35, .86, 0, math.radians(13.5))
    k = Netz()
    k.rbox((0, 3.9, .0), (.98, 7.8, .16), "flug_weiss", .02)
    k.rbox((0, 3.9, .09), (.80, 7.75, .03), "gummi_band", .008)
    for e in (-1, 1):
        k.rbox((e * .47, 3.9, .16), (.05, 7.8, .16), "flug_weiss", .01)
        k.tube([(e * .47, .2, .24), (e * .47, .2, .62), (e * .47, 7.5, .62), (e * .47, 7.5, .24)], .016, "schlepper_gelb", 8)
    for y in (0, 7.8):
        k.tube([(-.42, y, .03), (.42, y, .03)], .09, "flug_metall", 16)
    for i in range(26):
        k.rbox((0, .2 + i * .30, .108), (.76, .02, .008), "flug_dunkel", .002, 1)
    b.add(k, T)
    b.tube([(.38, .9, .8), (.38, 2.1, 1.98)], .07, "hydraulik", 12)
    b.tube([(.38, -2.2, .8), (.38, -2.4, 1.02)], .06, "hydraulik", 12)
    fz_common(b, 1.9, 2.95, .60)
    fz_common(b, 1.9, -3.02, .60, False)
    car("foerderband", b, [-.62, .2, 1.85], [1.9, 6.0, 1.0], [2.0, -1.9], .36, 1.92, .22, "Förderbandwagen", 6.5, 2.8)
    # Flughafenfeuerwehr
    b = Netz()
    hull(b, [(-5.4, .72), (5.0, .72), (5.1, 1.35), (5.05, 1.55), (-5.4, 1.55)], 2.9, "feuerrot", .06)
    seat = fz_cab(b, 2.86, 2.95, 5.02, 1.45, 3.35, "feuerrot", .46, 1.98)
    hull(b, [(-5.35, 1.50), (2.75, 1.50), (2.75, 3.15), (2.45, 3.42), (-5.1, 3.42), (-5.35, 3.2)], 2.86, "feuerrot", .08)
    for s in (-1, 1):
        for i in range(4):                                               # Rollladen der Gerätefächer
            y = -4.2 + i * 1.72
            b.rbox((s * 1.432, y, 2.28), (.03, 1.50, 1.25), "flug_metall", .008)
            for k in range(11):
                b.rbox((s * 1.449, y, 1.74 + k * .11), (.008, 1.46, .012), "flug_grau", .002, 1)
            b.rbox((s * 1.455, y, 1.72), (.03, .5, .04), "flug_dunkel", .008)
        b.rbox((s * 1.44, -.2, 1.30), (.012, 10.1, .16), "schild_gelb", .003, 1)
        text(b, "POMPIERS", "BebasNeue", .42, "schild_weiss", at(s * 1.437, -1.6, 2.98, s * HALF), .006)
        b.tube([(s * 1.2, -4.8, 3.55), (s * 1.2, 2.3, 3.55)], .025, "flug_metall", 8)
        for y in (-4.8, -1.2, 2.3):
            b.tube([(s * 1.2, y, 3.40), (s * 1.2, y, 3.55)], .02, "flug_metall", 6)
    hull(b, [(4.95, .55), (5.32, .60), (5.36, 1.05), (5.05, 1.15)], 2.9, "flug_dunkel", .05)
    fz_common(b, 2.7, 5.36, .86)
    fz_common(b, 2.8, -5.42, 1.05, False)
    b.rbox((0, 3.6, 3.42), (1.9, .30, .12), "leucht_blau", .04, 3)
    b.rbox((0, 3.6, 3.36), (2.0, .34, .05), "flug_dunkel", .01)
    b.rbox((0, 5.02, 1.72), (1.6, .03, .34), "flug_dunkel", .01)
    for s in (-1, 1):
        for i in range(9):
            b.rbox((s * (.18 + i * .15), -5.43, 1.95), (.10, .012, .9), "schild_gelb" if i % 2 else "feuerrot", .002, 1)
    b.revolve([(.30, 3.42), (.30, 3.50), (.16, 3.54), (.14, 3.80)], "flug_metall", 20, "z", (0, 2.1, 0))
    for y in (3.55, -1.9, -3.55):
        fender(b, y, .78, 2.92, "flug_dunkel")
    m = Netz()
    m.revolve([(.0005, -.10), (.13, -.10), (.15, .0), (.13, .12), (.0005, .14)], "feuerrot", 20, "z")
    m.tube([(0, -.10, .08), (0, .5, .08), (0, 1.15, .10)], [.10, .085, .06], "feuerrot", 18)
    m.tube([(0, 1.14, .10), (0, 1.32, .105)], [.075, .085], "flug_metall", 18, False)
    car("feuerwehr", b, seat, [2.9, 10.9, 3.5], [3.55, -1.9, -3.55], .66, 2.92, .42, "Flughafenfeuerwehr", 25, 6.0, (), dict(werfer=[0, 2.1, 3.92]))
    H.B.put("werfer_feuerwehr", m, at(0, 2.1, 3.86), bpy.data.objects["feuerwehr"], local=True)
    for k, h in (("gross", 4.8), ("mittel", 3.4)):
        H.B.put("treppe_" + k, stairs(h), at(0, 0, 0), local=True)
    H.extra["wagen"] = info
    H.fertig(out, "fahrzeuge")


def stairs(h):
    """Fahrbare Fluggasttreppe: oben Plattform bei y = 0 (zum Flugzeug), Stufen nach -y."""
    b = Netz()
    n = round(h / .19)
    rise, td = h / n, .27
    L = n * td
    b.rbox((0, .70, h - .03), (1.7, 1.4, .06), "riffelblech", .01)
    for i in range(n):
        b.rbox((0, -(i + .5) * td, h - (i + 1) * rise - .02), (1.5, td + .03, .04), "riffelblech", .006, 1)
        b.rbox((0, -(i + 1) * td, h - (i + 1) * rise - .002), (1.5, .03, .008), "lack_gelb", .002, 1)
    for e in (-1, 1):
        b.tube([(e * .80, 0, h - .16), (e * .80, -L, .10)], .09, "flug_weiss", 4)
        b.tube([(e * .82, 1.36, h + 1.0), (e * .82, 0, h + 1.0), (e * .82, -L, 1.0), (e * .82, -L, .1)], .026, "flug_metall", 10)
        b.flat([(e * .82, 0, h + .02), (e * .82, -L, .05), (e * .82, -L, .92), (e * .82, 0, h + .92)], "glas_halle", n=(e, 0, 0))
        b.flat([(e * .82, 0, h + .02), (e * .82, 1.36, h + .02), (e * .82, 1.36, h + .92), (e * .82, 0, h + .92)], "glas_halle", n=(e, 0, 0))
        for k in range(5):
            y = -L * k / 4
            b.tube([(e * .82, y, h + y / L * h + .05), (e * .82, y, h + y / L * h + 1.0)], .018, "flug_metall", 8)
        b.tube([(e * .82, 1.36, h), (e * .82, 1.36, h + 1.0)], .018, "flug_metall", 8)
        b.tube([(e * .75, .9, .5), (e * .75, .1, h - .1)], .05, "flug_weiss", 10)
        b.tube([(e * .75, -L * .45, .5), (e * .75, .2, h - .1)], .05, "flug_weiss", 10)
        for y in (.6, -L + .9):
            wheel(b, (e * .72, y, .32), .32, .22)
        b.tube([(e * 1.35, .2, .03), (e * 1.35, .2, .45), (e * .75, .2, .55)], .045, "flug_metall", 10)
        b.rbox((e * 1.35, .2, .02), (.3, .3, .03), "flug_metall", .008)
    b.rbox((0, (1.8 - L) / 2, .50), (1.3, L - .2, .16), "schlepper_gelb", .03)
    return b


def icon3(b, T, s, mat):
    """Tropfen als Zeichen auf dem Tank."""
    P = [(0, .5)] + [(.30 * math.cos(a), -.12 + .30 * math.sin(a)) for a in np.linspace(.35, -math.pi - .35, 21)]
    b.add(Netz().flat([(p[0] * s, -.012, p[1] * s) for p in P], mat, n=(0, -1, 0)), T)


# ---- Bahn, Rollwege, Lichter -----------------------------------------------------------------------------------------------------
def markings(H, zahlen=("09", "27"), vorfeld=True):
    m = H.z("markierung")
    q = lambda x0, y0, x1, y1, mat="markierung", z=.0: m.flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, n=(0, 0, 1))
    y, x0, x1, w = BAHN["y"], BAHN["x0"], BAHN["x1"], BAHN["b"]
    for e in (-1, 1):
        q(x0, y + e * (w / 2 - 1.2) - .45, x1, y + e * (w / 2 - 1.2) + .45)
    for s, xe, num in ((1, x0, zahlen[0]), (-1, x1, zahlen[1])):
        X = lambda a: xe + s * a
        for e in (-1, 1):
            for i in range(6):
                c = y + e * (2.7 + i * 3.0)
                q(min(X(6), X(36)), c - .9, max(X(6), X(36)), c + .9)
            q(min(X(400), X(445)), y + e * 9 - 3, max(X(400), X(445)), y + e * 9 + 3)
            for d, k in ((150, 3), (300, 3), (600, 2), (750, 2), (900, 1)):
                for i in range(k):
                    c = y + e * (6.5 + i * 3.0)
                    q(min(X(d), X(d + 22.5)), c - .9, max(X(d), X(d + 22.5)), c + .9)
        g = Netz()
        text(g, num, "BebasNeue", 15, "markierung", at(0, 0, 0), 0)
        T = at(X(46), y, .0, -HALF * s) @ at(0, 0, 0, 0, -HALF)
        m.add(g, T)
    c = x0 + 72
    while c < x1 - 100:
        q(c, y - .45, c + 30, y + .45)
        c += 50
    # Rollwegmittellinien und Haltelinien
    ty = ROLLWEG["y"]
    q(QUER[0] + 40, ty - .15, QUER[-1] - 40, ty + .15, "markierung_gelb")
    for i, x in enumerate(QUER):
        lead = []
        for s in (-1, 1):                                                # Bögen in beide Richtungen
            if (i == 0 and s < 0) or (i == len(QUER) - 1 and s > 0):
                continue
            for (cy, sg) in ((ty, 1), (y, -1)):
                P = [(x + s * 40 * (1 - math.cos(t)), cy + sg * 40 * (1 - math.sin(t))) for t in np.linspace(0, HALF, 13)]
                ribbon(m, P, .15, "markierung_gelb")
        q(x - .15, ty + 40, x + .15, y - 40, "markierung_gelb")
        hy = y - 75
        for k, dash in ((0, 0), (.6, 0), (1.2, 1), (1.8, 1)):
            for j in range(12 if dash else 1):
                a = x - 11.5 + j * 2.0 if dash else x - 11.5
                q(a, hy + k, a + (1.0 if dash else 23), hy + k + .3, "markierung_gelb")
    if not vorfeld:
        return
    # Vorfeld: Rollleitlinie, Einrolllinien, Standplätze
    q(-150, 128 - .15, 170, 128 + .15, "markierung_gelb")
    for x, ny, nr, r in ((40, 64, "1", 30), (-14, 60, "2", 20), (-44, 60, "3", 14), (-68, 62, "4", 9)):
        q(x - .15, ny + 3, x + .15, 128, "markierung_gelb")
        q(x - 3, ny + 5.5 - .15, x + 3, ny + 5.5 + .15, "markierung_gelb")
        g = Netz()
        text(g, nr, "BebasNeue", 4, "markierung_gelb", at(0, 0, 0), 0)
        m.add(g, at(x + 3.4, 108, 0, math.pi) @ at(0, 0, 0, 0, -HALF))
    for x in (75.5, 4.5, -29, -57, -82):                                 # rote Trennlinien der Standplätze
        q(x - .12, 58, x + .12, 118, "markierung_rot")
    q(-82, 117.9, 75.5, 118.1, "markierung_rot")
    # Fahrstraße entlang des Terminals
    q(-90, 55.9, 90, 56.05)
    q(-90, 48.6 - .7, -5, 48.75 - .7)
    for x in np.arange(-88, 88, 6):
        q(x, 51.95, x + 3, 52.1)
    for i in range(7):                                                   # Fußweg zu Gate 3 und 4
        for gx in (-40, -58):
            q(gx - 1.5, 47.2 + i * 1.3, gx + 1.5, 47.8 + i * 1.3)
    for x in (92.0, -96.0):                                              # Verbindung vom Vorfeld zum Rollweg
        q(x - .15, 128, x + .15, ty, "markierung_gelb")


def ribbon(m, P, w, mat):
    P = np.array(P)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    for i in range(len(P) - 1):
        a, b_, c, e = P[i] + n[i] * w, P[i] - n[i] * w, P[i + 1] - n[i + 1] * w, P[i + 1] + n[i + 1] * w
        m.flat([(*a, 0), (*b_, 0), (*c, 0), (*e, 0)], mat, n=(0, 0, 1))


def lights(H, zahlen=("09", "27"), wind=(150.0, 260.0), masten=((-131, 150), (127, 150)), luecke=110):
    def fix(lens, low=True):
        b = Netz()
        b.revolve([(.11, 0), (.11, .02), (.05, .04), (.05, .20), (.08, .22), (.08, .26)], "schlepper_gelb", 14, "z")
        b.revolve([(.07, .26), (.075, .31), (.05, .36), (.0005, .37)], lens, 14, "z")
        return b
    y, x0, x1, w = BAHN["y"], BAHN["x0"], BAHN["x1"], BAHN["b"]
    L = H.viel
    for x in np.arange(x0, x1 + 1, 60):
        for e in (-1, 1):
            L("licht_bahn", lambda: fix("bahnlicht_weiss"), at(x, y + e * (w / 2 + 1.5), 0))
    for k in range(16):
        c = y - w / 2 + 1.5 + k * (w - 3) / 15
        for x, m in ((x0 - 2, "gruen"), (x1 + 2, "rot")):
            L("licht_" + m, lambda: fix("bahnlicht_" + m), at(x, c, 0))
    for d in range(1, 15):                                               # Anfluglichter auf Stäben
        for x, s in ((x0, -1), (x1, 1)):
            for e in ((-2, -1, 0, 1, 2) if d != 10 else range(-7, 8)):
                L("licht_bahn", lambda: fix("bahnlicht_weiss"), at(x + s * (d * 30 + 10), y + e * 1.1, 0))
    ty, tb = ROLLWEG["y"], ROLLWEG["b"]
    for x in np.arange(QUER[0] + 25, QUER[-1] - 20, 30):
        for e in (-1, 1):
            if any(abs(x - q) < 26 for q in QUER) and e > 0 or (-luecke < x < luecke and e < 0):
                continue
            L("licht_rollweg", lambda: fix("bahnlicht_blau"), at(x, ty + e * (tb / 2 + 1.5), 0))
    for q in QUER:
        for yy in np.arange(ty + 32, y - 40, 20):
            for e in (-1, 1):
                L("licht_rollweg", lambda: fix("bahnlicht_blau"), at(q + e * (tb / 2 + 1.5), yy, 0))
    # PAPI links der Bahn (aus Anflugsicht), Schilder, Windsack
    b = H.z("platz")
    papi = []
    for s, xe in ((1, x0), (-1, x1)):
        for i in range(4):
            px, py = xe + s * 400, y + s * (w / 2 + 15 + i * 7)
            b.rbox((px, py, .55), (.7, 1.0, .35), "schlepper_gelb", .03)
            for e in (-.35, .35):
                b.tube([(px, py + e, 0), (px, py + e, .4)], .04, "flug_metall", 8)
            q = Netz().revolve([(.0005, 0), (.13, 0)], "papi", 20, "x")
            H.B.put(f"papi_{0 if s > 0 else 1}_{i}", q, at(px - s * .36, py, .56, 0 if s < 0 else math.pi), local=True)
            papi.append(0)
    names = {QUER[0]: "A", QUER[1]: "B", QUER[2]: "C"}
    for q, n in names.items():
        for e, t, bg, fg in ((-1, f"{n}  {zahlen[0]}-{zahlen[1]}", "schild_rot", "schild_weiss"), (1, n, "schild_dunkel", "schild_gelb")):
            T = at(q + e * 17, y - 74, .75, 0)
            ww = 3.0 if e < 0 else 1.2
            b.add(Netz().rbox((0, 0, 0), (ww, .25, .9), bg, .02), T)
            for r in (0, math.pi):
                text(b, t, "BebasNeue", .75, fg, T @ at(0, 0, 0, r) @ at(0, -.13, -.26), .002)
            for f in (-.4, .4):
                b.tube([(q + e * 17 + f * ww, y - 74, 0), (q + e * 17 + f * ww, y - 74, .4)], .04, "flug_metall", 8)
    wx, wy = wind
    b.revolve([(.5, 0), (.5, .15), (.12, .2), (.09, 6.0), (.05, 6.6)], "flug_weiss", 18, "z", (wx, wy, 0))
    s = Netz()
    for i in range(5):
        r0, r1 = .45 - i * .055, .45 - (i + 1) * .055
        P = [[(0 + r * math.cos(a), -(i + k) * .75, r * math.sin(a) - .05 * (i + k) ** 1.6 * .5) for a in np.linspace(0, TAU, 21)[:-1]] for k, r in ((0, r0), (1, r1))]
        s.loft(P, "windsack_rot" if i % 2 == 0 else "windsack_weiss", False, False)
        s.loft([p[::-1] for p in P], "windsack_rot" if i % 2 == 0 else "windsack_weiss", False, False)
    s.tube([(.45 * math.cos(a), 0, .45 * math.sin(a)) for a in np.linspace(0, TAU, 25)], .015, "flug_metall", 8, False)
    s.tube([(0, .1, 0), (0, -.2, 0)], .03, "flug_metall", 8)
    H.B.put("windsack", s, at(wx, wy, 6.35, 0), local=True)
    # Flutlichtmasten
    for x, yy in masten:
        b.revolve([(.6, 0), (.6, .3), (.32, .4), (.17, 24)], "flug_metall", 20, "z", (x, yy, 0))
        b.rbox((x, yy, 24.1), (4.2, .25, .25), "flug_metall", .02)
        for e in (-1.7, -.57, .57, 1.7):
            b.rbox((x + e, yy - .25, 24.0), (.85, .20, .60), "flug_grau", .03, 2, at(x + e, yy - .25, 24.0, 0, -.9) @ at(-x - e, -yy + .25, -24.0))
            q = Netz().rbox((0, -.11, 0), (.75, .02, .50), "mastlicht", .01)
            b.add(q, at(x + e, yy - .25, 24.0, 0, -.9))
        H.wand(x - .4, yy - .4, 0, x + .4, yy + .4, 5)
    H.extra["masten"] = [list(m) for m in masten]


def zaun(H, p, r):
    """Maschendraht mit Übersteigschutz zwischen zwei Punkten."""
    f = H.z("zaun")
    p, r = np.array(p, float), np.array(r, float)
    L_ = np.linalg.norm(r - p)
    n = round(L_ / 2.5)
    T = at(p[0], p[1], 0, math.atan2(*(r - p)[::-1]))
    for i in range(n + 1):
        H.viel("zaunpfosten", lambda: Netz().tube([(0, 0, 0), (0, 0, 2.4), (0, -.3, 2.8)], .035, "flug_metall", 8), T @ at(i * L_ / n, 0, 0))
    f.flat([tuple((T @ np.array([a, 0, z, 1]))[:3]) for a, z in ((0, .05), (L_, .05), (L_, 2.4), (0, 2.4))], "maschendraht", n=tuple((T[:3, 1])))
    for z in (.08, 1.25, 2.4):
        f.tube([tuple((T @ np.array([a, 0, z, 1]))[:3]) for a in (0, L_)], .018, "flug_metall", 6, False)
    f.tube([tuple((T @ np.array([a, -.28, 2.78, 1]))[:3]) for a in (0, L_)], .010, "flug_metall", 5, False)
    H.extra.setdefault("platten", []).append([*((p + r) / 2), 0, L_, .1, 2.6, math.atan2(*(r - p)[::-1])])


def forecourt(H):
    """Vorplatz: Poller, Haltestelle, Taxischild, Parkschranken."""
    b = H.z("vorplatz")
    for x in np.arange(-63, 64, 3.0):
        if any(abs(x - c) < 1.0 for c in (-33, 0, 33)):
            continue
        b.revolve([(.11, 0), (.11, .02), (.085, .03), (.085, .86), (.075, .90), (.0005, .91)], "flug_metall", 18, "z", (x, -11.3, 0))
        b.revolve([(.0865, .74), (.0865, .80)], "schild_gelb", 18, "z", (x, -11.3, 0))
        H.wand(x - .09, -11.39, 0, x + .09, -11.21, .9)
    sign(b, -33, -11.0, 3.6, 0, [("text", "Départs  Departures", "schild_gelb"), ("icon", "flug")], h=.5, hang=3.0)
    sign(b, 33, -11.0, 3.6, 0, [("icon", "koffer"), ("text", "Arrivées  Arrivals", "schild_gelb")], h=.5, hang=3.0)
    sign(b, 0, -11.0, 3.6, 0, [("icon", "pfeil"), ("text", "Terminal", "schild_gelb")], h=.5, hang=3.0)
    # Fahrgastunterstand
    x = 54.0
    y = -10.0
    for e in (-2.4, 2.4):
        b.rbox((x + e, y, 1.25), (.08, .08, 2.5), "flug_dunkel", .01)
        b.rbox((x + e, y + 1.3, 1.25), (.08, .08, 2.5), "flug_dunkel", .01)
    b.rbox((x, y + .65, 2.54), (5.2, 1.8, .08), "flug_dunkel", .02)
    b.flat([(x - 2.4, y + 1.3, .2), (x + 2.4, y + 1.3, .2), (x + 2.4, y + 1.3, 2.3), (x - 2.4, y + 1.3, 2.3)], "glas_halle", n=(0, 1, 0))
    H.wand(x - 2.4, y + 1.26, 0, x + 2.4, y + 1.34, 2.3)
    b.rbox((x, y + 1.0, .46), (3.0, .38, .05), "eiche", .012)
    for e in (-1.2, 1.2):
        b.rbox((x + e, y + 1.0, .22), (.06, .3, .44), "flug_dunkel", .01)
    H.wand(x - 1.5, y + .8, 0, x + 1.5, y + 1.2, .48)
    b.tube([(x - 3.2, y - .4, 0), (x - 3.2, y - .4, 2.7)], .035, "flug_metall", 10)
    b.rbox((x - 3.2, y - .4, 2.75), (.55, .05, .55), "schild_blau", .02)
    text(b, "BUS", "BebasNeue", .26, "schild_weiss", at(x - 3.2, y - .43, 2.66), 0)
    text(b, "BUS", "BebasNeue", .26, "schild_weiss", at(x - 3.2, y - .37, 2.66, math.pi), 0)
    # Parkplatz: Schranke
    for i, x in enumerate((-8.0, 8.0)):
        b.rbox((x - 2.6, -23.0, .55), (.36, .36, 1.1), "schild_gelb", .04, 3)
        b.rbox((x - 2.6, -23.2, .9), (.22, .03, .22), "flug_dunkel", .01)
        q = Netz()
        for k in range(8):
            q.rbox((.35 + k * .62, 0, 0), (.62, .05, .10), "schild_weiss" if k % 2 else "feuerrot", .006, 1)
        H.teil(f"schranke_{i}", q, at(x - 2.6, -23.0, .98), art="dreh", achse="y", grad=-84, text="Schranke", griff=[1.2, .6, .9])
        H.wand(x - 2.8, -23.2, 0, x - 2.4, -22.8, 1.1)
    # Zaun mit Übersteigschutz links und rechts des Terminals
    zaun(H, (-66.2, 20), (-300, 20))
    zaun(H, (66.2, 40), (88, 40))
    zaun(H, (104, 40), (300, 40))
    zaun(H, (88, 40), (88, 12))
    zaun(H, (104, 40), (104, 12))


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vehicles(out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = Bau("vorfeld")
    bridge(H, 1, (53.5, 50.0), (45.4, 70.085), 4.8, 9.9, 9.9, "flug_navy")
    bridge(H, 2, (-2.0, 50.0), (-9.42, 64.6), 3.4, 7.2, 7.2, "flug_koralle")
    tower(H, 96.0, 24.0)
    hangar(H, -162.0, -108.0, 60.0, 104.0)
    firestation(H, 112.0, 133.0, 70.0, 88.0)
    markings(H)
    lights(H)
    forecourt(H)
    from fluggeraete import geraete, werkstatt
    geraete(H)
    werkstatt(H)
    H.fertig(out, "vorfeld")


if __name__ == "__main__":
    main(sys.argv[1])
