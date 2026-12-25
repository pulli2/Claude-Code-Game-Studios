"""Bodengeräte und Kleinteile auf dem Vorfeld. Wird von flugvorfeld.py aufgerufen; Maße in Metern."""
import math
import random

import numpy as np
from flugkern import Netz, at, text

TAU, HALF = math.tau, math.pi / 2


def rad(b, c, r=.16, w=.09):
    b.revolve([(.0005, -w / 2), (r * .55, -w / 2), (r * .58, -w * .3), None, (r * .6, -w / 2), (r * .94, -w / 2), (r, -w * .3), (r, w * .3), (r * .94, w / 2), (r * .6, w / 2), None, (r * .58, w * .3), (r * .55, w / 2), (.0005, w / 2)], "reifen", 20, "x", c)
    b.revolve([(.0005, -w * .52), (r * .5, -w * .50)], "felge", 16, "x", c)
    b.revolve([(r * .5, w * .50), (.0005, w * .52)], "felge", 16, "x", c)


def kegel():
    b = Netz().rbox((0, 0, .02), (.40, .40, .04), "flug_dunkel", .012)
    b.revolve([(.145, .04), (.112, .22)], "kegel", 24, "z")
    b.revolve([(.112, .22), (.078, .40)], "schild_weiss_matt", 24, "z")
    b.revolve([(.078, .40), (.032, .66), (.026, .70), (.0005, .705)], "kegel", 24, "z")
    return b


def bremsklotz():
    """Zwei Gummikeile mit Seil."""
    b = Netz()
    for e in (-1, 1):
        b.loft([[(x, e * .62 + y, z) for y, z in ((-.10, 0), (.10, 0), (.05, .16), (-.05, .16))] for x in (-.32, .32)], "warngelb", True, True)
        for x in (-.2, 0, .2):
            b.rbox((x, e * .62, .08), (.05, .19, .10), "flug_dunkel", .01)
    b.tube([(.34, -.62, .05), (.44, -.3, .02), (.40, .1, .02), (.46, .4, .02), (.34, .62, .05)], .011, "schlauch", 6)
    return b


def container():
    """Luftfrachtcontainer LD3: Alu mit abgeschrägter Unterkante und Plane."""
    b = Netz()
    P = [(-.78, 0), (.78, 0), (1.22, .46), (1.22, 1.62), (-.78, 1.62)]
    b.loft([[(x, y, z) for x, z in P] for y in (-.76, .76)], "container_alu", True, True)
    for y in (-.77, .77):                                                   # Rahmen
        Q = [(x, y, z) for x, z in P]
        for a, c in zip(Q, Q[1:] + Q[:1]):
            b.tube([a, c], .028, "flug_metall", 6)
    for x, z in P:
        b.tube([(x, -.77, z), (x, .77, z)], .028, "flug_metall", 6)
    b.rbox((.18, -.775, .84), (1.62, .012, 1.24), "plane_blau", .006)
    for x in (-.45, .1, .65):
        b.rbox((x, -.786, .84), (.045, .008, 1.26), "gurt", .002, 1)
    b.rbox((.18, -.786, .60), (1.62, .008, .045), "gurt", .002, 1)
    text(b, "AKE 40217 LM", "BebasNeue", .16, "schild_dunkel", at(-.785, 0, 1.25, -HALF), .002)
    for z in (.5, .9):
        b.rbox((-.785, 0, z), (.012, 1.46, .03), "flug_metall", .003, 1)
    return b


def transportwagen(mit=True):
    b = Netz()
    b.rbox((.2, 0, .44), (2.2, 1.66, .09), "warngelb", .015)
    b.rbox((.2, 0, .36), (1.9, .12, .12), "flug_dunkel", .015)
    for k in range(9):
        b.revolve([(.0005, -.75), (.03, -.75), (.03, .75), (.0005, .75)], "flug_metall", 10, "y", (-.75 + k * .24, 0, .50))
    for x in (-.55, .95):
        for y in (-.62, .62):
            rad(b, (x, y, .19), .19, .12)
            b.rbox((x, y * .97, .33), (.10, .10, .12), "flug_dunkel", .01)
    b.tube([(-.85, 0, .34), (-1.35, 0, .30), (-1.75, 0, .42)], .03, "warngelb", 8)
    b.revolve([(.045, -.012), (.07, 0), (.045, .012)], "flug_metall", 16, "z", (-1.80, 0, .43))
    if mit:
        b.add(container(), at(.0, 0, .535))
    return b


def bodenstrom():
    """Fahrbares Stromaggregat mit Kabel."""
    b = Netz()
    b.rbox((0, 0, .86), (1.35, 2.5, 1.05), "flug_weiss", .06, 3)
    b.rbox((0, 0, .30), (1.2, 2.7, .12), "flug_dunkel", .02)
    for s in (-1, 1):
        b.rbox((s * .68, -.45, .95), (.012, 1.1, .62), "flug_dunkel", .006)
        for k in range(9):
            b.rbox((s * .69, -.45, .68 + k * .068), (.016, 1.04, .022), "flug_grau", .003, 1)
        b.rbox((s * .682, .70, 1.02), (.014, .62, .48), "stahl_gebuerstet", .01)
        for y in (-.85, .85):
            rad(b, (s * .60, y, .24), .24, .16)
        text(b, "GPU 90 kVA", "BebasNeue", .20, "flug_navy", at(s * .688, .72 if s > 0 else -.0 + .72, 1.30, s * HALF), .002)
    b.rbox((0, 0, 1.40), (1.2, 2.2, .04), "warngelb", .015)
    b.revolve([(.06, 1.42), (.06, 1.66), (.075, 1.68)], "flug_heiss", 16, "z", (.35, -.9, 0))
    b.tube([(0, 1.35, .32), (0, 1.9, .28), (0, 2.25, .5)], .03, "flug_dunkel", 8)
    b.revolve([(.0005, 1.42), (.05, 1.42), (.05, 1.50), (.03, 1.53), (.0005, 1.535)], "leucht_amber_klein", 16, "z", (-.35, .8, 0))
    P = [(-.70, .9, .75), (-.95, 1.0, .35), (-1.2, .9, .03)]
    for k in range(40):
        a = k * .5
        P.append((-1.7 + (.50 - k * .003) * math.cos(a), .5 + (.50 - k * .003) * math.sin(a), .03 + .03 * (k // 13)))
    b.tube(P, .026, "schlauch", 8)
    return b


def klimawagen():
    b = Netz()
    b.rbox((0, 0, 1.05), (1.7, 3.0, 1.35), "flug_weiss", .05, 3)
    b.rbox((0, 0, .32), (1.5, 3.2, .14), "flug_dunkel", .02)
    for y in (-.8, 0, .8):
        b.revolve([(.33, 1.73), (.33, 1.80), (.29, 1.80), (.29, 1.74), (.0005, 1.74)], "flug_dunkel", 28, "z", (0, y, 0))
        for k in range(5):
            b.add(Netz().rbox((0, 0, 1.76), (.56, .05, .01), "flug_grau", .002, 1), at(0, y, 0, k * math.pi / 5))
    for s in (-1, 1):
        for y in (-1.1, 1.1):
            rad(b, (s * .74, y, .27), .27, .18)
        for k in range(12):
            b.rbox((s * .852, -.5, .60 + k * .072), (.014, 1.5, .03), "flug_grau", .003, 1)
        b.rbox((s * .852, .95, 1.1), (.014, .7, .9), "stahl_gebuerstet", .01)
    P = [(.6, 1.52, .8), (1.0, 2.0, .35), (1.6, 2.6, .22), (2.6, 2.8, .22), (3.4, 2.4, .22)]
    b.tube(P, .19, "schild_gelb_matt", 16)
    for a in np.linspace(0, 1, 26):
        i = min(int(a * 4), 3)
        t = a * 4 - i
        p = np.array(P[i]) * (1 - t) + np.array(P[i + 1]) * t
        b.revolve([(.186, -.012), (.202, 0), (.186, .012)], "flug_dunkel", 16, "y" if i < 2 else "x", tuple(p))
    return b


def leitwand():
    """Kunststoff-Schrammbord, rot oder weiß wechselnd, 2 m."""
    b = Netz()
    for i, m in enumerate(("schild_rot", "schild_weiss_matt")):
        x0 = -1 + i
        prof = [(-.30, 0), (.30, 0), (.30, .12), (.14, .34), (.10, .82), (-.10, .82), (-.14, .34), (-.30, .12)]
        b.loft([[(x, y, z) for y, z in prof] for x in (x0 + .01, x0 + .99)], m, True, True)
    return b


def muldenkipper():
    b = Netz()
    prof = [(-1.7, .25), (1.7, .25), (2.1, 1.45), (-2.1, 1.45)]
    b.loft([[(x, y, z) for x, z in prof] for y in (-.85, .85)], "tonne_gruen", True, True)
    for x in np.linspace(-1.5, 1.5, 6):
        for s in (-1, 1):
            b.rbox((x, s * .87, .85), (.08, .06, 1.15), "tonne_gruen", .01)
    for s in (-1, 1):
        b.rbox((0, s * .87, 1.44), (4.2, .10, .10), "tonne_gruen", .02)
    for x in (-1.4, 1.4):
        b.rbox((x, 0, .13), (.12, 1.5, .24), "flug_dunkel", .02)
    return b


def seecontainer(mat, txt):
    b = Netz()
    L, W, h = 6.06, 2.44, 2.59
    b.rbox((0, 0, h / 2), (L - .12, W - .12, h - .16), mat, .01, 1)
    for x in np.arange(-L / 2 + .24, L / 2 - .2, .28):
        for s in (-1, 1):
            b.rbox((x, s * (W / 2 - .035), h / 2), (.13, .05, h - .34), mat, .012, 1)
    for x in (-L / 2 + .06, L / 2 - .06):
        for y in (-W / 2 + .06, W / 2 - .06):
            b.rbox((x, y, h / 2), (.13, .13, h), mat, .008)
            for z in (.07, h - .07):
                b.rbox((x, y, z), (.18, .17, .13), "flug_metall", .008)
    for z in (.08, h - .06):
        for s in (-1, 1):
            b.rbox((0, s * (W / 2 - .05), z), (L, .10, .13), mat, .008)
            b.rbox((s * (L / 2 - .05), 0, z), (.10, W, .13), mat, .008)
    for y in (-.85, -.35, .35, .85):
        b.tube([(L / 2 + .02, y, .15), (L / 2 + .02, y, h - .12)], .018, "flug_metall", 8)
        b.rbox((L / 2 + .035, y + .08, 1.1), (.02, .22, .04), "flug_metall", .005)
    b.rbox((L / 2 - .005, 0, h / 2), (.02, .02, h - .3), "flug_spalt", .002, 1)
    text(b, txt, "BebasNeue", .42, "schild_weiss_matt", at(-1.2, -W / 2 - .012, 1.6), .003)
    return b


def loeschwagen():
    b = Netz()
    b.revolve([(.0005, .36), (.12, .38), (.20, .46), (.20, 1.15), (.13, 1.27), (.05, 1.31), (.05, 1.38)], "feuerrot", 28, "z")
    rad(b, (-.26, 0, .24), .24, .07)
    rad(b, (.26, 0, .24), .24, .07)
    b.tube([(-.22, 0, .24), (.22, 0, .24)], .018, "flug_metall", 8)
    b.tube([(-.16, .16, .5), (-.18, .34, 1.15), (.18, .34, 1.15), (.16, .16, .5)], .016, "flug_metall", 8)
    b.tube([(.05, 0, 1.33), (.26, -.05, 1.2), (.28, -.05, .75), (.24, -.05, .55)], .016, "schlauch", 8)
    b.rbox((0, -.202, .85), (.20, .008, .28), "schild_weiss_matt", .003)
    return b


def hydrant(b, x, y, r=.42):
    b.revolve([(r, .0), (r, .012), (r - .05, .014), (r - .06, .010), (.0005, .010)], "flug_metall", 28, "z", (x, y, 0))
    b.revolve([(r + .16, .003), (r + .02, .004)], "markierung_rot", 28, "z", (x, y, 0))
    b.rbox((x, y, .016), (.20, .05, .012), "flug_dunkel", .004, 1)


def geraete(H):
    r = random.Random(21)
    b = H.z("geraete")
    K = lambda x, y: H.viel("kegel", kegel, at(x, y, 0, r.random() * 3))
    # Kegel um Tragflächen und Triebwerke
    for x, y in ((11.5, 103), (68.5, 103), (20.0, 90.5), (60.0, 90.5), (30.0, 78.0), (50.4, 80.2), (40.0, 128.6), (-30.5, 85), (2.5, 85), (-19.5, 74.5), (-8.2, 74.0), (-14, 99.5), (-56.8, 73.2), (-31.2, 73.2), (-44, 88.8), (-75.6, 70.5), (-60.4, 70.5), (-68, 78)):
        K(x, y)
    for x, y in ((40.0, 71.35), (-14.0, 64.4), (-44.0, 62.6)):
        H.viel("bremsklotz", bremsklotz, at(x, y, 0, 0))
    # Abstellfläche für Geräte an der Terminalwand und östlich des Tankwagens
    for i in range(5):
        H.viel("uld_wagen", transportwagen, at(10.0 + i * 3.9, 47.9, 0, math.pi if False else 0))
    H.wand(8.0, 47.0, 0, 27.6, 48.8, 2.1)
    H.viel("bodenstrom", bodenstrom, at(33.0, 66.5, 0, .1))
    H.wand(32.2, 65.1, 0, 33.8, 67.9, 1.5)
    H.viel("bodenstrom", bodenstrom, at(-21.5, 63.0, 0, -.15))
    H.wand(-22.3, 61.7, 0, -20.7, 64.4, 1.5)
    H.viel("klimawagen", klimawagen, at(30.0, 72.5, 0, -.1))
    H.wand(29.0, 70.9, 0, 31.0, 74.2, 1.8)
    for i, x in enumerate((82.0, 85.2, 88.4)):
        H.viel("klimawagen" if i == 1 else "bodenstrom", klimawagen if i == 1 else bodenstrom, at(x, 64.0, 0, r.uniform(-.04, .04)))
        H.wand(x - .9, 62.4, 0, x + .9, 65.6, 1.8)
    for k in range(2):
        for i in range(6):
            H.viel("uld_wagen" if (i + k) % 3 else "leer_wagen", transportwagen if (i + k) % 3 else (lambda: transportwagen(False)), at(82.5 + i * 3.9, 71.0 + k * 3.0, 0, 0))
        H.wand(80.6, 70.1 + k * 3.0, 0, 104.6, 71.9 + k * 3.0, 2.1)
    # Lagerecke mit Containern neben der Feuerwache
    for x, y, rz, m, t in ((127.0, 53.0, 0, "flug_navy", "LUMIÈRE CARGO"), (127.0, 56.0, 0, "flug_koralle", "CORAIL"), (119.5, 54.4, 0, "flug_gruen", "ALIZÉ")):
        b.add(seecontainer(m, t), at(x, y, 0, rz))
        H.wand(x - 3.05, y - 1.25, 0, x + 3.05, y + 1.25, 2.6)
    b.add(seecontainer("flug_grau", "OUTILLAGE"), at(127.0, 54.5, 2.6, .0))
    b.add(muldenkipper(), at(118.0, 60.5, 0, .05))
    H.wand(115.9, 59.6, 0, 120.1, 61.4, 1.5)
    for i in range(7):
        H.viel("leitwand", leitwand, at(113.5 + i * 2.06, 64.5 + (.05 if i % 2 else 0), 0, r.uniform(-.02, .02)))
    H.wand(112.5, 64.2, 0, 126.9, 64.8, .82)
    for x, y in ((8.2, 60.0), (74.0, 60.0), (-28.2, 58.6), (-56.2, 58.6), (-81.0, 60.2), (-106.0, 66.0)):
        H.viel("loeschwagen", loeschwagen, at(x, y, 0, r.uniform(-.4, .4)))
        H.wand(x - .3, y - .25, 0, x + .3, y + .3, 1.3)
    for x, y in ((22.5, 97.0), (57.5, 97.0), (-22.0, 80.0), (-6.0, 80.0)):
        hydrant(b, x, y)
    for x in range(-150, 131, 24):                                          # Schachtdeckel und Entwässerungsrinne
        hydrant(b, x + 3.0, 121.5, .36)
    b.rbox((-14, 57.2, .004), (300, .22, .012), "flug_dunkel", .001, 1)
    for x in np.arange(-160, 132, .5):
        pass
    # Absperrung am Fußweg zu Gate 3 und 4
    for gx in (-40, -58):
        for e in (-1, 1):
            for k in range(4):
                H.viel("pfosten_rw", pfosten, at(gx + e * 2.05, 47.4 + k * 2.4, 0))
            b.tube([(gx + e * 2.05, 47.4 + k * 1.2, .93 - .06 * (k % 2)) for k in range(7)], .012, "kegel", 6)


def pfosten():
    b = Netz().revolve([(.20, 0), (.20, .05), (.05, .08), (.028, .10), (.028, .98), (.0005, 1.0)], "kegel", 18, "z")
    b.revolve([(.030, .50), (.030, .68)], "schild_weiss_matt", 18, "z")
    return b


# ---- Werkstatt im Hangar -------------------------------------------------------------------------------------------------
def triebwerk():
    """Ausgebautes Mantelstromtriebwerk auf Transportgestell, Länge 3,4 m, Bläser nach -y."""
    b = Netz()
    C = (0, 0, 1.75)
    b.revolve([(1.02, -1.55), (1.07, -1.62), (1.13, -1.55), (1.15, -1.0), (1.13, -.55), None, (1.13, -.55), (1.00, -.55), (1.00, -1.0), (1.02, -1.55)], "stahl_gebuerstet", 56, "y", C)
    b.revolve([(.0005, -1.72), (.12, -1.62), (.24, -1.42), (.29, -1.22)], "flug_dunkel", 32, "y", C)
    for i in range(24):
        a = TAU * i / 24
        blatt = []
        for t in np.linspace(0, 1, 6):
            rr, tw, w = .28 + .72 * t, .35 + .75 * t, .10 + .06 * t
            blatt.append([(w * math.sin(tw) * e + .012 * f, -1.25 - w * math.cos(tw) * e, rr) for e, f in ((-1, 0), (0, 1), (1, 0), (0, -1))])
        b.add(Netz().loft(blatt, "flug_metall", True, True) or b, at(*C) @ at(0, 0, 0, 0, 0, a))
    b.revolve([(1.00, -.55), (.62, -.50), (.55, -.35), (.60, -.1), (.66, .15), (.62, .40), (.50, .55), (.52, .9), (.58, 1.15), (.55, 1.4), (.44, 1.55)], "container_alu", 44, "y", C)
    b.revolve([(.40, 1.45), (.34, 1.6), (.18, 1.95), (.02, 2.1), (.0005, 2.1)], "flug_heiss", 32, "y", C)
    for y in (-.38, .16, .56, 1.16):                                      # Flansche mit Schrauben
        R = {-.38: .58, .16: .68, .56: .53, 1.16: .60}[y]
        b.revolve([(R, y - .015), (R + .035, y - .015), (R + .035, y + .015), (R, y + .015)], "flug_metall", 44, "y", C)
        for i in range(28):
            a = TAU * i / 28
            b.rbox((C[0] + (R + .02) * math.cos(a), y - .02, C[2] + (R + .02) * math.sin(a)), (.018, .02, .018), "flug_dunkel", .003, 1)
    r = random.Random(4)
    for i in range(22):                                                     # Leitungen
        a = r.uniform(0, TAU)
        R, y0, y1, da = r.uniform(.64, .72), r.uniform(-.45, .1), r.uniform(.4, 1.3), r.uniform(-.9, .9)
        P = [(C[0] + R * math.cos(a + da * t), y0 + (y1 - y0) * t, C[2] + R * math.sin(a + da * t)) for t in np.linspace(0, 1, 9)]
        b.tube(P, r.choice((.010, .014, .022)), r.choice(("flug_metall", "stahl_gebuerstet", "flug_dunkel", "messing_matt")), 8)
    for a, y, s in ((3.6, .2, .30), (4.4, .1, .36), (5.3, .3, .28), (4.9, .75, .24)):
        b.rbox((C[0] + .74 * math.cos(a), y, C[2] + .74 * math.sin(a)), (s, s * 1.4, s * .8), "flug_grau", .03)
    for x in (-.75, .75):                                                   # Gestell
        b.rbox((x, .1, .32), (.12, 3.2, .14), "warngelb", .015)
        for y in (-.9, .9):
            b.tube([(x, y - .35, .38), (x, y, 1.45), (x, y + .35, .38)], .045, "warngelb", 10)
            b.rbox((x * .95, y, 1.50), (.20, .30, .12), "flug_dunkel", .02)
        for y in (-1.35, 1.55):
            rad(b, (x, y, .15), .15, .10)
    for y in (-1.3, .1, 1.5):
        b.rbox((0, y, .32), (1.5, .10, .12), "warngelb", .015)
    return b


def schwerlastregal(seed):
    r = random.Random(seed)
    b = Netz()
    for x in (-1.5, 1.5):
        for y in (-.5, .5):
            b.rbox((x, y, 2.1), (.09, .07, 4.2), "flug_navy", .006)
        for z in np.arange(.3, 4.0, .6):
            b.tube([(x, -.48, z), (x, .48, z + .45)], .014, "flug_navy", 6, False)
    for z in (.18, 1.45, 2.72, 3.95):
        for y in (-.48, .48):
            b.rbox((0, y, z), (2.95, .05, .11), "kegel", .006)
        b.rbox((0, 0, z + .07), (2.92, 1.0, .03), "flug_metall", .004, 1)
        x = -1.35
        while x < 1.2 and z < 3.9:
            w, d, h = r.uniform(.35, .75), r.uniform(.5, .85), r.uniform(.25, .85)
            if x + w > 1.4:
                break
            m = r.choice(("karton_braun", "karton_braun", "kiste", "flug_grau", "plane_blau", "flug_koralle"))
            b.rbox((x + w / 2, r.uniform(-.05, .05), z + .085 + h / 2), (w, d, h), m, .012)
            b.rbox((x + w / 2, -d / 2 - .012, z + .085 + h * .62), (w * .4, .012, h * .22), "papier", .002, 1)
            x += w + r.uniform(.04, .18)
    return b


def werkzeugwagen(mat="feuerrot"):
    b = Netz().rbox((0, 0, .56), (.78, .48, .80), mat, .02)
    b.rbox((0, 0, .98), (.82, .52, .04), "flug_dunkel", .01)
    z = .22
    for h in (.20, .16, .12, .10, .10):
        b.rbox((0, -.245, z + h / 2), (.72, .02, h - .012), mat, .006)
        b.rbox((0, -.262, z + h - .030), (.62, .022, .016), "stahl_gebuerstet", .004)
        z += h
    b.tube([(.40, -.18, .86), (.48, -.18, .90), (.48, .18, .90), (.40, .18, .86)], .014, "stahl_gebuerstet", 8)
    for x in (-.32, .32):
        for y in (-.18, .18):
            rad(b, (x, y, .07), .07, .035)
    r = random.Random(3)
    for i in range(7):                                                      # Werkzeug obenauf
        x, y, a = r.uniform(-.3, .3), r.uniform(-.16, .16), r.uniform(0, 3)
        b.add(Netz().rbox((0, 0, .012), (.20, .018, .010), "flug_metall", .003, 1).rbox((.10, 0, .012), (.034, .042, .012), "flug_metall", .006), at(x, y, 1.0, a))
    b.rbox((.18, .10, 1.06), (.22, .14, .12), "flug_navy", .015)
    return b


def bock():
    """Hydraulischer Dreibeinheber."""
    b = Netz().revolve([(.11, .25), (.11, 1.05), (.07, 1.08), (.07, 1.38), (.045, 1.40), (.045, 1.55), (.07, 1.58), (.0005, 1.62)], "warngelb", 20, "z")
    for i in range(3):
        a = TAU * i / 3
        c, s = math.cos(a), math.sin(a)
        b.tube([(c * .10, s * .10, .95), (c * .72, s * .72, .06)], .035, "warngelb", 10)
        b.tube([(c * .10, s * .10, .32), (c * .60, s * .60, .20)], .022, "warngelb", 8)
        b.revolve([(.11, 0), (.11, .03), (.05, .06)], "flug_dunkel", 16, "z", (c * .74, s * .74, 0))
    b.tube([(.10, 0, .45), (.34, .05, .52), (.62, .08, .95)], .014, "flug_dunkel", 8)
    return b


def fass(mat):
    b = Netz().revolve([(.27, 0), (.29, .015), (.285, .03), (.285, .28), (.30, .295), (.285, .31), (.285, .57), (.30, .585), (.285, .60), (.285, .86), (.29, .875), (.27, .885), (.265, .87), (.0005, .868)], mat, 30, "z")
    b.revolve([(.035, .868), (.035, .885), (.0005, .886)], "flug_metall", 12, "z", (.16, .05, 0))
    return b


def werkbank():
    b = Netz().rbox((0, 0, .88), (2.6, .75, .06), "holz_wand", .008)
    for x in (-1.2, 1.2):
        for y in (-.3, .3):
            b.rbox((x, y, .43), (.07, .07, .85), "flug_grau", .008)
    b.rbox((-.75, 0, .62), (.7, .62, .42), "flug_navy", .012)
    for k in range(3):
        b.rbox((-.75, -.32, .48 + k * .14), (.64, .016, .125), "flug_navy", .006)
        b.rbox((-.75, -.335, .52 + k * .14), (.22, .018, .014), "stahl_gebuerstet", .004)
    b.rbox((0, 0, .18), (2.4, .6, .03), "flug_metall", .004)
    b.rbox((0, .36, 1.55), (2.6, .03, 1.2), "flug_grau", .006)               # Lochwand mit Werkzeug
    r = random.Random(8)
    for i in range(18):
        x, z, L = -1.15 + i * .135, 1.75 - .35 * (i % 2), r.uniform(.14, .30)
        b.rbox((x, .335, z), (.018, .012, L), "flug_metall", .004, 1)
        b.rbox((x, .335, z + L / 2), (.05, .014, .045), "flug_metall" if i % 3 else "feuerrot", .008)
    b.rbox((.85, -.12, .97), (.12, .22, .12), "flug_navy", .015)            # Schraubstock
    b.rbox((.85, -.25, 1.00), (.16, .05, .08), "flug_metall", .008)
    b.rbox((.85, -.05, 1.00), (.16, .05, .08), "flug_metall", .008)
    b.tube([(.76, -.33, .94), (.94, -.33, .94)], .008, "flug_metall", 8)
    b.rbox((.1, .05, .96), (.36, .24, .10), "kiste", .01)
    b.rbox((0, .30, 2.22), (2.2, .10, .05), "leucht_linie", .01)
    return b


def werkstatt(H):
    x0, y0 = -162.0, 60.0
    b = H.z("werkstatt")
    r = random.Random(12)
    for i in range(6):
        y = 63.4 + i * 3.25
        b.add(schwerlastregal(i), at(x0 + 1.0, y, 0, HALF))
        H.wand(x0 + .4, y - 1.6, 0, x0 + 1.6, y + 1.6, 4.2)
    H.viel("triebwerk", triebwerk, at(-152.5, 93.5, 0, .35))
    H.wand(-153.8, 91.6, 0, -151.2, 95.6, 2.8)
    H.viel("triebwerk", triebwerk, at(-153.5, 85.0, 0, HALF + .1))
    H.wand(-155.6, 83.8, 0, -151.4, 86.2, 2.8)
    for i, y in enumerate((64.5, 67.6, 70.7)):
        b.add(werkbank(), at(-108.75, y, 0, -HALF))
        H.wand(-109.2, y - 1.35, 0, -108.2, y + 1.35, 1.0)
    for i, (x, y, a, m) in enumerate(((-111.6, 64.2, -1.4, 0), (-111.9, 68.4, -1.8, 1), (-131.0, 90.5, .6, 0), (-139.4, 84.2, 2.2, 0), (-150.0, 90.0, 1.0, 1), (-109.0, 74.2, -HALF, 0), (-109.0, 75.2, -HALF, 1), (-109.0, 76.2, -HALF, 0))):
        H.viel("werkzeugwagen_" + ("r", "b")[m], (lambda: werkzeugwagen("feuerrot")) if m == 0 else (lambda: werkzeugwagen("flug_navy")), at(x, y, 0, a))
        H.wand(x - .4, y - .4, 0, x + .4, y + .4, 1.0)
    for x, y in ((-137.6, 80.6), (-141.0, 78.2), (-119.6, 84.4), (-117.8, 86.0), (-121.2, 82.8)):
        H.viel("bock", bock, at(x, y, 0, x))
        H.wand(x - .3, y - .3, 0, x + .3, y + .3, 1.6)
    for i in range(9):
        m = ("flug_navy", "flug_grau", "flug_koralle")[i % 3]
        H.viel("fass_" + m, (lambda m=m: fass(m)), at(-109.2 - (i % 3) * .64, 97.0 + i // 3 * .64, .14))
    for k in range(6):
        b.rbox((-109.85, 96.75 + k * .36, .12), (2.0, .12, .03), "kiste", .004, 1)
    for k in range(3):
        b.rbox((-110.7 + k * .85, 97.65, .055), (.12, 2.1, .10), "kiste", .004, 1)
    H.wand(-110.9, 96.6, 0, -108.8, 98.7, 1.0)
    H.viel("bodenstrom", bodenstrom, at(-114.0, 92.0, 0, .3))
    H.wand(-114.9, 90.6, 0, -113.1, 93.4, 1.5)
    H.viel("loeschwagen", loeschwagen, at(-126.0, 61.0, 0, math.pi))
    H.viel("loeschwagen", loeschwagen, at(-158.8, 101.5, 0, 1.2))
    # Meisterbüro in der Ecke
    X, Y = -118.5, 63.0
    b.rbox((X, Y, .06), (7.0, 5.0, .12), "sichtbeton", .01)
    b.rbox((X, Y, 3.0), (7.2, 5.2, .16), "flug_weiss", .02)
    for x, y, w, d in ((X, 65.45, 7.0, .1), (X - 3.45, Y, .1, 5.0), (X + 3.45, Y, .1, 5.0)):
        b.rbox((x, y, .62), (w, d, 1.0), "paneel", .01)
        b.rbox((x, y, 2.72), (w, d, .42), "paneel", .01)
        n = 5
        for i in range(n + 1):
            e = -.5 + i / n
            b.rbox((x + (w - .1) * e if w > 1 else x, y + (d - .1) * e if d > 1 else y, 1.8), (.08, .08, 1.5), "flug_weiss", .006)
        g = H.z("werkstatt_glas")
        P = [(x - w / 2, y, 1.1), (x + w / 2, y, 1.1), (x + w / 2, y, 2.5), (x - w / 2, y, 2.5)] if w > 1 else [(x, y - d / 2, 1.1), (x, y + d / 2, 1.1), (x, y + d / 2, 2.5), (x, y - d / 2, 2.5)]
        g.flat(P, "glas_halle", n=(0, 1, 0) if w > 1 else (1, 0, 0))
    b.rbox((X, 60.35, 1.5), (7.0, .1, 2.9), "wand_airport", .006)
    b.rbox((X, 64.2, .85), (2.4, .9, .05), "holz_wand", .008)
    for e in (-1.1, 1.1):
        b.rbox((X + e, 64.2, .47), (.05, .8, .72), "flug_grau", .008)
    b.rbox((X + .3, 64.2, 1.15), (.62, .05, .38), "flug_dunkel", .01)
    b.rbox((X + .3, 64.2, .90), (.08, .10, .14), "flug_dunkel", .008)
    text(b, "Werkstattleitung", "BebasNeue", .34, "schild_dunkel", at(X, 65.52, 2.62, math.pi), .004)
    H.wand(X - 3.55, 60.2, 0, X + 3.55, 65.55, 3.1)
    H.lampe(X, 62.8, 2.8, 1.0, 5)
    # Flächen und Beschriftung
    f = H.z("hangar_boden")
    for (ax, ay), (bx, by) in (((-157.5, 80.5), (-148.5, 80.7)), ((-157.5, 98.0), (-148.5, 98.2)), ((-157.5, 80.5), (-157.3, 98.2)), ((-148.7, 80.5), (-148.5, 98.2)), ((-113.0, 62.0), (-112.8, 78.0)), ((-113.0, 77.8), (-108.2, 78.0))):
        f.flat([(ax, ay, .013), (bx, ay, .013), (bx, by, .013), (ax, by, .013)], "lack_gelb", n=(0, 0, 1))
    b.rbox((-135.0, 60.17, 9.4), (19.0, .05, 2.4), "flug_navy", .01)
    text(b, "BOURGOGNE AVIATION", "BebasNeue", 1.7, "schild_weiss_matt", at(-135.0, 60.21, 8.72, math.pi), .02)
