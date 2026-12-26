"""Dampflokomotive der Achsfolge 2'C1' („231“) mit Schlepptender: Triebwerk mit beweglichen Stangen, begehbarer Führerstand."""
import numpy as np

from zuege import *  # noqa: F403

R = .95                                                                 # Treibrad
KURBEL = .33
ZA = .95                                                                # Zylinderachse
TREIB = (2.0, 0.0, -2.0)
STANGE = 3.25


def treibrad(kurbel=True):
    """Speichenradsatz mit Gegengewicht und Kurbelzapfen; rechts eilt links um 90 Grad vor (Zapfen rechts oben)."""
    b = Netz()
    b.add(radsatz(R, 0, "dampf_rot", speichen=16))
    for sg in (-1, 1):
        T = np.eye(4) if sg > 0 else at(0, 0, 0, 0, HALF)               # Zapfen links um 90 Grad versetzt
        q = Netz()
        x = sg * .748
        q.revolve([(R - .075, x - .062), None, (R - .15, x - .055), None, (R - .15, x + .055), None, (R - .075, x + .062)], "dampf_rot", 56, "x")
        q.revolve([(.09, x - .08), None, (.19, x - .08), (.20, x - .05), (.20, x + .05), (.19, x + .08), None, (.09, x + .08)], "dampf_rot", 32, "x")
        for k in range(16):
            a = TAU * (k + .5) / 16
            c, s_ = math.cos(a), math.sin(a)
            rings = []
            for rr, w, t in ((.17, .040, .030), (.45, .030, .024), (R - .14, .036, .028)):
                rings.append([(x + t * math.cos(u) * 1.2, rr * c - w * math.sin(u) * s_, rr * s_ + w * math.sin(u) * c) for u in np.linspace(0, TAU, 10, endpoint=False)])
            q.loft(rings, "dampf_rot", False, False)
        w = np.linspace(-.62, .62, 15) - HALF                           # Gegengewicht gegenüber dem Zapfen (oben)
        P = [((R - .13) * math.cos(t), (R - .13) * math.sin(t)) for t in w] + [(.44 * math.cos(t), .44 * math.sin(t) - .16) for t in w[::-1]]
        wange(q, P, x - .058, x + .062, "dampf_rot", .008)
        P = [(.12 * math.cos(t), KURBEL + .12 * math.sin(t)) for t in np.linspace(0, math.pi, 12)] + [(.19 * math.cos(t), .19 * math.sin(t)) for t in np.linspace(math.pi, TAU, 14)]
        wange(q, P, sg * .80, sg * .848, "dampf_rot", .008)
        zylinder(q, (sg * .84, 0, KURBEL), (sg * (1.04 if kurbel else .94), 0, KURBEL), .052, "zug_blank", 20, .004)
        zylinder(q, (sg * .80, 0, 0), (sg * .86, 0, 0), .095, "zug_blank", 24, .006)
        b.add(q, T)
    return b


def laufrad(r, n=10):
    b = Netz()
    b.add(radsatz(r, 0, "dampf_rot", speichen=n))
    for sg in (-1, 1):
        x = sg * .748
        b.revolve([(r - .075, x - .06), None, (r - .12, x - .05), None, (r - .12, x + .05), None, (r - .075, x + .06)], "dampf_rot", 40, "x")
        b.revolve([(.09, x - .07), None, (.14, x - .07), None, (.14, x + .07), None, (.09, x + .07)], "dampf_rot", 24, "x")
        for k in range(n):
            a = TAU * k / n
            c, s_ = math.cos(a), math.sin(a)
            b.loft([[(x + t * math.cos(u) * 1.2, rr * c - w * math.sin(u) * s_, rr * s_ + w * math.sin(u) * c) for u in np.linspace(0, TAU, 8, endpoint=False)] for rr, w, t in ((.12, .034, .026), (r - .11, .028, .024))], "dampf_rot", False, False)
    return b


def stange(l, x0, x1, h0, h1, auge0, auge1, mat="zug_blank"):
    """Stange von (0,0) nach (l,0) in der yz-Ebene mit Lageraugen und Doppel-T-Kehle."""
    b = Netz()
    P = []
    P += [(auge0 * math.cos(t), auge0 * math.sin(t)) for t in np.linspace(HALF * .75, TAU - HALF * .75, 16)]
    P += [(auge0 * 1.3, -h0 / 2), (l - auge1 * 1.3, -h1 / 2)]
    P += [(l + auge1 * math.cos(t), auge1 * math.sin(t)) for t in np.linspace(-math.pi + HALF * .75, math.pi - HALF * .75, 16)]
    P += [(l - auge1 * 1.3, h1 / 2), (auge0 * 1.3, h0 / 2)]
    wange(b, P, x0, x1, mat, .005, glatt=30)
    xo = max(x0, x1, key=abs)
    sg = 1 if xo > 0 else -1
    b.add(Netz().rbox((0, l / 2, 0), (.004, l - auge0 * 1.6 - auge1 * 1.6, min(h0, h1) * .55), "zug_dg", .001, 1), at(xo, 0, 0, 0, math.atan2(0, l)))
    for y, r in ((0, auge0), (l, auge1)):
        zylinder(b, (xo - sg * .002, y, 0), (xo + sg * .022, y, 0), r * .62, "zug_blank", 24, .004)
        zylinder(b, (xo, y, 0), (xo + sg * .034, y, 0), r * .22, "messing", 12, .003)
        b.rbox((xo - sg * .02, y, r + .02), (.035, .05, .05), "messing", .008)
    return b


def rohr(b, pts, r, mat="zug_kupfer", n=10):
    """Rohrleitung mit gerundeten Ecken."""
    P = [np.asarray(p, float) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, c = P[i - 1] - P[i], P[i + 1] - P[i]
        q = min(r * 4, np.linalg.norm(a) * .45, np.linalg.norm(c) * .45)
        s, e = P[i] + a / np.linalg.norm(a) * q, P[i] + c / np.linalg.norm(c) * q
        out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * P[i] + t * t * e for t in (0, .33, .67, 1)]
    b.tube(out + [P[-1]], r, mat, n)


def handrad(b, p, r, T=None, mat="zug_hahn_rot"):
    q = Netz()
    q.tube([(r * math.cos(t), 0, r * math.sin(t)) for t in np.linspace(0, TAU, 20)], r * .14, mat, 8, cap=False)
    for k in range(4):
        q.tube([(0, 0, 0), (r * math.cos(k * HALF), 0, r * math.sin(k * HALF))], r * .10, mat, 6)
    q.revolve([(r * .24, -.012), (r * .24, .012), None, (1e-4, .012)], "messing", 12, "y")
    b.add(q, at(*p) if T is None else at(*p) @ T)


def manometer(b, p, r, e=-1, wert=.6):
    """Druckmesser: Messinggehäuse, weißes Zifferblatt mit Teilstrichen, Zeiger. Blickt nach -y."""
    x, y, z = p
    b.revolve([(1e-4, .03), (r, .03), None, (r, -.012), (r * .9, -.018), None, (r * .88, -.006)], "messing", 32, "y", (x, y, z))
    b.revolve([(r * .89, -.004), None, (1e-4, -.004)][::-1], "taste_weiss", 32, "y", (x, y, z))
    for k in range(13):
        a = math.radians(225 - k * 22.5)
        l0, l1 = (r * .66, r * .82) if k % 3 == 0 else (r * .73, r * .82)
        b.tube([(x + l0 * math.cos(a), y - .006, z + l0 * math.sin(a)), (x + l1 * math.cos(a), y - .006, z + l1 * math.sin(a))], r * .016, "zug_schwarz", 4)
    a = math.radians(225 - wert * 270)
    b.tube([(x - r * .15 * math.cos(a), y - .009, z - r * .15 * math.sin(a)), (x + r * .70 * math.cos(a), y - .009, z + r * .70 * math.sin(a))], [r * .04, r * .012], "taste_rot", 6)
    b.revolve([(r * .88, -.014), (1e-4, -.016)][::-1], "zug_glaslinse", 24, "y", (x, y, z))


def dampflok():
    L = 14.4
    F = Fahrzeug("dampflok", "Dampflok 231", L, art="dampf", vmax=120, masse=96, kraft=170, leistung=1900, kurbel=KURBEL, stange=STANGE, treib=list(TREIB), rtreib=R, zyl=[1.0, ZA])
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    ZK, RK = 2.82, .86                                                  # Kesselachse, Halbmesser
    # Kessel mit Bekleidungsringen
    a.revolve([(RK, -2.3), (RK, 1.0), (RK * .975, 4.15)][::1], "dampf_gruen", 72, "y", (0, 0, ZK))
    for y, r in ((-2.28, RK), (-1.1, RK), (.1, RK), (1.3, RK * .997), (2.6, RK * .986), (4.12, RK * .976)):
        a.revolve([(r + .001, y - .035), None, (r + .012, y - .030), (r + .012, y + .030), None, (r + .001, y + .035)], "messing", 72, "y", (0, 0, ZK))
    # Rauchkammer
    a.revolve([(RK * .975, 4.15), None, (RK + .03, 4.15), (RK + .03, 5.72), (RK + .02, 5.76), (RK - .01, 5.78), None, (.70, 5.78)], "dampf_schwarz", 72, "y", (0, 0, ZK))
    for y in (4.22, 5.66):
        for k in range(44):
            t = TAU * k / 44
            zylinder(a, ((RK + .028) * math.cos(t), y, ZK + (RK + .028) * math.sin(t)), ((RK + .044) * math.cos(t), y, ZK + (RK + .044) * math.sin(t)), .014, "dampf_schwarz", 8)
    a.revolve([(.76, 5.77), (.76, 5.80), (.70, 5.835), (.45, 5.90), (.2, 5.935), (1e-4, 5.94)], "dampf_schwarz", 64, "y", (0, 0, ZK))   # Rauchkammertür
    a.revolve([(.765, 5.785), (.772, 5.80), (.765, 5.815)], "zug_blank", 64, "y", (0, 0, ZK))
    for k in range(14):                                                 # Vorreiber
        t = TAU * k / 14
        a.add(Netz().rbox((0, 0, 0), (.05, .035, .11), "zug_blank", .010), at(.785 * math.cos(t), 5.80, ZK + .785 * math.sin(t), 0, 0, HALF - t))
    for z in (-.30, .30):                                               # Türbänder
        a.tube([(-.84, 5.80, ZK + z), (-.72, 5.86, ZK + z), (-.35, 5.925, ZK + z), (.10, 5.945, ZK + z)], .022, "dampf_schwarz", 8)
    zylinder(a, (-.84, 5.80, ZK - .42), (-.84, 5.80, ZK + .42), .024, "zug_blank", 12)
    zylinder(a, (0, 5.90, ZK), (0, 6.02, ZK), .05, "zug_blank", 20, .006)
    handrad(a, (0, 6.03, ZK), .15, None, "zug_blank")
    a.tube([(-.55, 5.90, ZK + .52), (0, 5.95, ZK + .60), (.55, 5.90, ZK + .52)], .015, "zug_chrom", 10)
    a.revolve([(1e-4, 5.965), (.135, 5.962), None, (.135, 5.94), None, (.10, 5.93)][::-1], "zug_hahn_rot", 36, "y", (0, 0, ZK - .42))
    text(a, "231", "BebasNeue", .13, "schrift_messing", at(0, 5.968, ZK - .465, math.pi), .004, "c", .01)
    # Schornstein, Dome
    a.revolve([(.34, RK - .10), (.27, RK + .02), (.225, RK + .10), (.215, RK + .30), (.235, RK + .52), (.27, RK + .56), (.275, RK + .60), (.25, RK + .62), None, (.19, RK + .62), None, (.18, RK)], "dampf_schwarz", 40, "z", (0, 5.0, ZK))
    a.revolve([(.272, RK + .565), (.283, RK + .585), (.272, RK + .605)], "messing", 40, "z", (0, 5.0, ZK))
    a.revolve([(.48, RK - .15), (.38, RK + .02), (.335, RK + .12), (.33, RK + .32), (.29, RK + .44), (.18, RK + .52), (1e-4, RK + .55)], "dampf_gruen", 44, "z", (0, 1.9, ZK))
    a.revolve([(.336, RK + .14), (.345, RK + .16), (.336, RK + .18)], "messing", 44, "z", (0, 1.9, ZK))
    q = [(math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), math.copysign(abs(math.sin(t)) ** .55, math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
    a.loft([[(x * .34 * k, .15 + y * .55 * k, ZK + z) for x, y in q] for z, k in ((RK - .14, 1.06), (RK + .20, 1.0), (RK + .30, .93), (RK + .35, .75), (RK + .37, .4))], "dampf_gruen", False, True)
    a.revolve([(.13, .0), (.13, .04), (.10, .06), (1e-4, .065)], "zug_blank", 24, "z", (0, .15, ZK + RK + .36))
    for sg in (-1, 1):                                                  # Sandfallrohre
        for y in (-.12, .15, .42):
            t0 = .72
            P = [(sg * RK * 1.01 * math.sin(t), y, ZK + RK * 1.01 * math.cos(t)) for t in np.linspace(t0 * .55, 1.75, 9)]
            rohr(a, [(sg * .26, y, ZK + RK + .10)] + P + [(sg * .86, y * 1.4 - .2, 1.7)], .018, "dampf_schwarz", 8)
    for x in (-.13, .13):                                               # Sicherheitsventile
        a.revolve([(.07, RK - .02), (.07, RK + .10), None, (.045, RK + .10), (.045, RK + .26), (.06, RK + .28), None, (.03, RK + .28)], "messing", 20, "z", (x, -1.7, ZK))
    # Langkessel-Handstangen, Leitungen
    for sg in (-1, 1):
        ang = .98
        x, z = sg * (RK + .075) * math.sin(ang), ZK + (RK + .075) * math.cos(ang)
        a.tube([(x, -2.2, z), (x, 4.2, z), (sg * (RK + .10) * math.sin(ang), 5.6, z)], .017, "zug_chrom", 10)
        for y in (-2.0, -.6, .8, 2.2, 3.6, 5.2):
            zylinder(a, (sg * RK * .96 * math.sin(ang), y, ZK + RK * .96 * math.cos(ang)), (x, y, z), .013, "zug_blank", 10)
            zylinder(a, (x, y - .025, z), (x, y + .025, z), .027, "zug_blank", 14, .004)
        rohr(a, [(sg * .93, -2.2, 2.55), (sg * .93, 1.0, 2.55), (sg * .88, 1.1, 2.75), (sg * .80, 1.25, 2.95)], .028)
        rohr(a, [(sg * .955, -2.2, 2.42), (sg * .955, 3.4, 2.42), (sg * .955, 3.5, 2.2), (sg * .96, 3.55, 1.95)], .020)
        rohr(a, [(sg * .95, -2.2, 2.32), (sg * .95, 4.0, 2.32), (sg * .97, 4.1, 2.15), (sg * 1.0, 4.35, 1.7)], .016, "zug_schwarz")
        for y in (-1.6, .5, 2.4):
            a.rbox((sg * .91, y, 2.44), (.05, .03, .32), "dampf_schwarz", .006)
        a.revolve([(.06, 0), (.06, .02), (.03, .03), (.03, .09)], "messing", 16, "z", (sg * .80, 1.25, 2.92))
        # Einströmrohr zum Zylinder
        rohr(a, [(sg * .80, 4.6, 2.55), (sg * 1.02, 4.6, 2.35), (sg * 1.04, 4.6, 1.5)], .13, "dampf_schwarz", 18)
    # Stehkessel und Aschkasten
    prof = lambda k, z0: [(-.86 * k, z0), (-.90 * k, 2.4), (-.86 * k, 3.1), (-.70 * k, 3.52), (-.35 * k, 3.70), (0, 3.73), (.35 * k, 3.70), (.70 * k, 3.52), (.86 * k, 3.1), (.90 * k, 2.4), (.86 * k, z0)]
    R0 = rounded(prof(1, 1.35), .12, 4)
    a.loft([[(x, y, z) for x, z in R0] for y in (-2.25, -4.25)], "dampf_gruen", True, False)
    for y in (-2.30, -3.3, -4.2):
        o = grow(R0, .010)
        for yy, n in ((y - .03, 0), (y + .03, 1)):
            pass
        g = Netz().loft([[(x, y - .03, z) for x, z in o], [(x, y + .03, z) for x, z in o]], "messing", False, False)
        a.add(g)
    for y in np.arange(-3.9, -2.4, .28):                                # Stehbolzen, Waschluken
        for z in (1.75, 2.0, 2.25):
            for sg in (-1, 1):
                zylinder(a, (sg * .875, y, z), (sg * .91, y, z), .012, "dampf_gruen", 8)
    for sg in (-1, 1):
        for y in (-3.7, -2.8):
            zylinder(a, (sg * .84, y, 2.72), (sg * .93, y, 2.72), .055, "messing", 16, .008)
    u.rbox((0, -3.2, 1.15), (1.0, 2.0, .5), "dampf_schwarz", .04)
    # Umlauf mit Trittblech und roter Kante
    zu = 2.02
    for sg in (-1, 1):
        a.rbox((sg * 1.18, .75, zu - .015), (.50, 9.9, .03), "zug_riffel", .004)
        a.rbox((sg * 1.425, .75, zu - .05), (.018, 9.9, .12), "dampf_rot", .004)
        a.rbox((sg * 1.436, .75, zu - .05), (.004, 9.8, .018), "messing", .001, 1)
        for y in (-3.6, -1.9, .1, 2.0, 3.6):
            wange(a, [(y - .012, zu - .03), (y + .012, zu - .03), (y + .012, zu - .22), (y - .012, zu - .22)], sg * .60, sg * 1.38, "dampf_schwarz", .002)
        for k in range(4):                                              # vorn hinab zur Pufferbohle
            a.rbox((sg * 1.10, 5.78 + k * .19, 1.90 - k * .165), (.50, .20, .025), "zug_riffel", .004)
        for x in (.86, 1.34):
            wange(a, [(5.66, zu - .10), (5.68, zu), (6.50, 1.33), (6.50, 1.24)], sg * x - .01, sg * x + .01, "dampf_rot", .002)
        # Windleitblech
        P = rounded([(4.35, 2.04), (5.95, 2.04), (6.12, 2.35), (6.12, 3.15), (5.95, 3.42), (4.55, 3.42), (4.35, 3.2)], .16, 5)
        wange(a, P, sg * 1.385, sg * 1.400, "dampf_schwarz", .003, holes=[rounded([(4.75, 2.55), (5.7, 2.55), (5.7, 2.78), (4.75, 2.78)], .10, 5)])
        a.tube([(sg * 1.41, 4.55, 3.30), (sg * 1.43, 4.62, 3.30), (sg * 1.43, 5.85, 3.30), (sg * 1.41, 5.92, 3.30)], .012, "zug_chrom", 8)
        for y in (4.7, 5.75):
            for z in (2.5, 3.15):
                a.tube([(sg * 1.385, y, z), (sg * .86, y, z - .02)], .014, "dampf_schwarz", 8)
    # Luftpumpe links, Speisewasserpumpe rechts, Lichtmaschine
    zylinder(a, (-1.14, 3.0, zu + .02), (-1.14, 3.0, zu + .42), .15, "dampf_schwarz", 24, .01)
    zylinder(a, (-1.14, 3.0, zu + .46), (-1.14, 3.0, zu + .82), .13, "dampf_schwarz", 24, .01)
    for k in range(7):
        a.revolve([(.15, 0), (.168, .004), (.168, .012), (.15, .016)], "dampf_schwarz", 24, "z", (-1.14, 3.0, zu + .08 + k * .045))
    rohr(a, [(-1.14, 3.0, zu + .82), (-1.14, 3.0, zu + .95), (-.95, 3.0, zu + 1.05), (-.75, 3.0, zu + 1.10)], .022)
    behaelter(a, -.9, 1.6, 1.16, zu + .22, .16, "dampf_schwarz")
    behaelter(a, -.9, 1.6, -1.16, zu + .22, .16, "dampf_schwarz")
    zylinder(a, (1.10, 3.1, zu + .02), (1.10, 3.1, zu + .30), .12, "dampf_schwarz", 20, .01)
    a.rbox((1.10, 3.1, zu + .38), (.20, .26, .16), "messing", .02)
    a.revolve([(1e-4, -.16), (.10, -.15), (.12, -.05), (.12, .08), (.07, .15), (1e-4, .16)], "dampf_schwarz", 24, "y", (.45, 4.0, ZK + RK + .02))
    # Rahmen, Pufferbohle
    for sg in (-1, 1):
        P = [(-6.35, 1.05), (-6.35, 1.48), (-3.0, 1.62), (3.2, 1.62), (4.0, 1.48), (6.5, 1.30), (6.5, .92), (5.9, .92), (5.5, 1.12), (3.8, 1.12), (3.2, .72), (-3.0, .72), (-3.6, 1.05)]
        wange(u, rounded(P, .08, 4), sg * .545, sg * .575, "dampf_rot", .004)
    for y in (-2.9, -1.0, 1.0, 3.0, 5.2):
        u.rbox((0, y, 1.25), (1.1, .04, .5), "dampf_rot", .005)
    u.rbox((0, 6.54, 1.10), (2.66, .07, .50), "dampf_rot", .012)
    a.rbox((0, 6.1, 1.33), (1.7, .85, .025), "zug_riffel", .004)
    for x in (-.875, .875):
        puffer(u, x, 6.575, 1.05, 1)
    haken(u, 6.575, 1.03, 1)
    text(a, "231 C 041", "BebasNeue", .17, "schrift_weiss", at(-.0, 6.578, 1.215, math.pi), .0, "c", .012)
    for x, z in ((-.92, 1.50), (.92, 1.50), (0, 3.90)):                  # Laternen
        y = 6.42 if z < 2 else 5.62
        zylinder(a, (x, y - .16, z), (x, y, z), .125, "dampf_schwarz", 28, .012)
        a.rbox((x, y - .08, z + .13), (.07, .08, .05), "dampf_schwarz", .012)
        lampe_rund(a, (x, y, z), .105, 1, "zug_licht", "messing")
        F.scheinwerfer((x, y + .02, z), 1, "weiss")
        if z < 2:
            zylinder(a, (x, y - .08, 1.34), (x, y - .08, z - .12), .02, "dampf_schwarz", 10)
        else:
            a.rbox((x, y - .10, z - .15), (.10, .16, .12), "dampf_schwarz", .015)
    for sg in (-1, 1):                                                  # Schienenräumer
        P = [(5.95, 1.0), (6.45, 1.0), (6.52, .22), (6.40, .16), (6.25, .62)]
        wange(u, rounded(P, .05), sg * .74, sg * .78, "dampf_rot", .003)
    # Zylinder und Schieberkasten
    for sg in (-1, 1):
        x = sg * 1.0
        zylinder(u, (x, 4.02, ZA), (x, 5.12, ZA), .335, "dampf_schwarz", 40, .012)
        for y in (4.04, 5.10):
            u.revolve([(.335, y - .03), None, (.36, y - .03), (.36, y + .03), None, (.335, y + .03)], "zug_blank", 40, "y", (x, 0, ZA))
        u.revolve([(.33, 5.12), (.28, 5.17), (.12, 5.20), (1e-4, 5.205)], "zug_blank", 40, "y", (x, 0, ZA))
        for k in range(12):
            t = TAU * k / 12
            zylinder(u, (x + .30 * math.cos(t), 5.13, ZA + .30 * math.sin(t)), (x + .30 * math.cos(t), 5.18, ZA + .30 * math.sin(t)), .018, "zug_schraube", 6)
        zylinder(u, (x + sg * .02, 3.95, ZA + .50), (x + sg * .02, 5.20, ZA + .50), .17, "dampf_schwarz", 32, .012)
        u.rbox((sg * .92, 4.57, ZA + .25), (.50, .95, .40), "dampf_schwarz", .05, 3)
        u.rbox((sg * .72, 4.57, ZA + .15), (.45, .9, .5), "dampf_schwarz", .04)
        zylinder(u, (x, 3.94, ZA), (x, 4.03, ZA), .08, "messing", 18, .006)
        for y in (4.15, 5.0):
            zylinder(u, (x, y, ZA - .33), (x, y, ZA - .42), .022, "messing", 10)
        for z in (-.13, .13):                                           # Gleitbahnen
            u.rbox((x, 3.32, ZA + z), (.10, 1.36, .045), "zug_blank", .006)
        u.rbox((sg * .80, 2.72, ZA + .06), (.50, .05, .60), "dampf_rot", .01)
        F.A.setdefault("rauch", []).append([sg * 1.0, 5.15, ZA - .42, "zylinder"])
        wange(u, rounded([(1.25, 1.62), (1.95, 1.62), (1.78, 1.18), (1.42, 1.18)], .04), sg * .88, sg * .92, "dampf_rot", .003)
    F.A["rauch"].append([0, 5.0, ZK + RK + .64, "schlot"])
    F.A["rauch"].append([0, -1.7, ZK + RK + .30, "ventil"])
    F.A["pfeife"] = [.35, -2.0, ZK + RK + .1]
    a.revolve([(.02, 0), (.02, .10), None, (.045, .10), (.045, .13), None, (.04, .15), (.04, .32), (.02, .345), (1e-4, .35)], "messing", 18, "z", (.35, -2.0, ZK + RK - .05))
    # Radsätze
    t = treibrad().mesh("treibrad")
    F.gestell(0, Netz().rbox((0, 0, 1.0), (.1, .1, .1), "dampf_schwarz", .01), TREIB, R, t)
    v = Netz()
    for sg in (-1, 1):
        P = [(-1.25, .46), (-1.25, .60), (-.55, .82), (.55, .82), (1.25, .60), (1.25, .46), (.9, .40), (-.9, .40)]
        wange(v, rounded(P, .06), sg * .60, sg * .64, "dampf_rot", .005)
        for y in (-1.05, 1.05):
            v.rbox((sg * .60, y, .48), (.12, .22, .24), "dampf_schwarz", .015)
        for k in range(5):
            v.rbox((sg * .60, 0, .56 - k * .022), (.09, 1.1 - k * .16, .018), "zug_feder", .004)
    v.rbox((0, 0, .72), (1.2, .5, .16), "dampf_rot", .02)
    lr = laufrad(.48).mesh("laufrad")
    F.gestell(4.60, v, (-1.05, 1.05), .48, lr)
    n = Netz()
    for sg in (-1, 1):
        wange(n, rounded([(-.75, .55), (-.75, .75), (-.3, .95), (.3, .95), (1.3, 1.0), (1.3, .85), (.35, .50)], .05), sg * .92, sg * .97, "dampf_rot", .005)
        achslager(n, sg * .90, 0, .58, sg, "dampf_schwarz")
        for k in range(6):
            n.rbox((sg * .95, 0, 1.12 - k * .022), (.09, 1.2 - k * .17, .018), "zug_feder", .004)
    F.gestell(-4.25, n, (0,), .58, laufrad(.58, 11).mesh("schlepprad"))
    # Stangen
    for sg, s_ in ((1, "r"), (-1, "l")):
        k = stange(2.0, sg * .868, sg * .918, .10, .10, .115, .115)
        k.add(stange(2.0, sg * .868, sg * .918, .10, .10, .115, .115), at(0, 0, 0, 0, math.pi))
        F.B.put(f"kuppel_{s_}", k, at(0, 0, R + KURBEL), local=True)
        F.B.put(f"treib_{s_}", stange(STANGE, sg * .955, sg * 1.015, .15, .115, .15, .10), at(0, 0, R + KURBEL), local=True)
        c = Netz()
        c.rbox((sg * 1.0, 0, 0), (.13, .34, .20), "zug_blank", .015)
        zylinder(c, (sg * 1.0, .1, 0), (sg * 1.0, 1.55, 0), .042, "zug_chrom", 18)
        c.rbox((sg * 1.09, -.02, -.24), (.03, .06, .42), "zug_blank", .008)
        F.B.put(f"kreuz_{s_}", c, at(0, STANGE, ZA), local=True)
        g = Netz()                                                      # Gegenkurbel mit Schwingenstange
        wange(g, rounded([(-.05, -.05), (.05, -.05), (.05, .27), (-.05, .27)], .04), sg * 1.03, sg * 1.06, "zug_blank", .004)
        zylinder(g, (sg * 1.055, 0, .22), (sg * 1.10, 0, .22), .035, "zug_blank", 14)
        F.B.put(f"gegen_{s_}", g, at(0, 0, R + KURBEL), local=True)
        F.B.put(f"schwing_{s_}", stange(1.55, sg * 1.07, sg * 1.10, .06, .05, .065, .05), at(0, 0, R), local=True)
        q = Netz()                                                      # Schwinge
        ar = [(1.4 - 1.4 * math.cos(t), 1.4 * math.sin(t)) for t in np.linspace(-.24, .24, 11)]
        wange(q, [(y - .035, z) for y, z in ar] + [(y + .035, z) for y, z in ar[::-1]], sg * 1.02, sg * 1.06, "zug_blank", .005)
        q.tube([(sg * 1.05, .02, -.30), (sg * 1.085, 0, -.52)], .026, "zug_blank", 8)
        zylinder(q, (sg * .90, 0, 0), (sg * 1.10, 0, 0), .04, "zug_blank", 14, .004)
        F.B.put(f"schwinge_{s_}", q, at(0, 1.6, 1.42), local=True)
        h = stange(2.25, sg * 1.0, sg * 1.025, .05, .045, .045, .04)
        zylinder(h, (sg * 1.02, 2.2, .02), (sg * 1.02, 2.62, .02), .022, "zug_chrom", 12)
        F.B.put(f"schieber_{s_}", h, at(0, 1.62, 1.45), local=True)
    # ---- Führerhaus
    zf, y0, y1 = 1.62, -6.45, -4.05
    sek = Schnitt([(0, 4.02), (.85, 3.90, 1.0), (1.40, 3.42, .28), (1.40, 1.55, 0), (1.38, 1.40, .03), (0, 1.40)])
    K = Kasten(sek, y0, y1, dict(r=.002), dict(r=.002))
    loch, reg = [], []
    for sd in (1, -1):
        w = K.seite(-4.95, 2.62, -4.30, 3.30, .06, sd)
        t = K.seite(-6.60, 1.5, -5.92, 3.36, .10, sd)
        w2 = K.seite(-5.72, 2.62, -5.08, 3.30, .06, sd)
        loch += [w, t, w2]
        for g in (w, w2):
            q = grow(g, .03)
            a.skin(K.S, [min(p[0] for p in q) - .02, max(p[0] for p in q) + .02], sorted([sd * sek.v_z(3.4), sd * sek.v_z(2.5)]), "messing", holes=[g], outline=[q], offset=.004, flip=True, near=0)
        scheibe(a, K.S, w, True, glas="glas_klar", rand="messing", innen=False)
        l1, l2 = K.seite(-5.86, 1.62, -4.16, 2.48, .08, sd), K.seite(-5.84, 1.64, -4.18, 2.46, .07, sd)
        a.skin(K.S, [-5.9, -4.1], sorted([sd * sek.v_z(2.52), sd * sek.v_z(1.58)]), "messing", holes=[l2], outline=[l1], offset=.002, flip=True, near=0)
        schrift(a, K, "231 C 041", "BebasNeue", .28, "schrift_messing", -5.02, 1.92, sd, .03)
    vm = sek.v_z(3.46)
    reg = [([[(-20, -vm), (20, -vm), (20, vm), (-20, vm)]], "dampf_schwarz")]
    a.skin(K.S, np.linspace(y0, y1, 6), sek.grid(), "dampf_gruen", holes=loch, regions=reg, flip=True, near=.012)
    innenhaut(i, K, "dampf_kabine", .035, 1.45, y0, y1, loch)
    ringv = ring(K, y1, .0)
    fens = [rounded([(sg * .98, 2.85), (sg * 1.30, 2.85), (sg * 1.30, 3.30), (sg * .98, 3.42)][::sg], .04) for sg in (1, -1)]
    kl = [(x, z) for x, z in grow(R0, -.01)]
    for sg, m in ((1, "dampf_gruen"), (-1, "dampf_kabine")):
        a.flat([(p[0], y1 + sg * .015, p[2]) for p in ringv], m, holes=[[(x, y1 + sg * .015, z) for x, z in f] for f in fens], n=(0, sg, 0))
    for f in fens:
        a.flat([(x, y1, z) for x, z in f], "glas_klar", n=(0, 1, 0))
        a.tube([(x, y1 + .016, z) for x, z in f + f[:1]], .016, "messing", 6, cap=False)
    d.rbox((0, -5.2, 4.06), (.8, .9, .09), "dampf_schwarz", .03)
    i.rbox((0, (y0 + y1) / 2 - .1, zf - .025), (2.70, 2.55, .05), "zug_boden_holz", .004)
    i.rbox((0, y0 - .42, zf - .01), (1.5, .66, .02), "zug_riffel", .003)
    F.wand(-1.40, y0 - .7, zf - .25, 1.40, y1, zf)
    F.wand(-1.42, y1 - .1, zf, 1.42, y1 + .05, 4.0)
    F.wand(-.90, -4.30, zf, .90, y1, 3.8)
    for sg in (-1, 1):
        F.wand(sg * 1.34, -5.92, zf, sg * 1.42, y1, 3.6)
        F.wand(sg * 1.34, -6.0, 3.40, sg * 1.42, y0, 3.6)
        F.wand(sg * 1.34, -5.92, 1.4, sg * 1.42, y0 - .1, zf)
        griff(a, (sg * 1.40, -5.88, 1.62), (sg * 1.40, -5.88, 3.1), (sg, 0, 0), ab=.06)
        griff(a, (sg * 1.40, y0 + .03, 1.62), (sg * 1.40, y0 + .03, 3.1), (sg, 0, 0), ab=.06)
        trittstufen(u, sg * 1.46, -6.20, (1.34, 1.02, .70, .40), sg, .42, .22)
        F.A.setdefault("einstieg", []).append([sg * 1.95, -6.15, sg * .95, -6.10, zf])
        i.rbox((sg * 1.32, -5.35, 2.60), (.14, 1.3, .035), "zug_mahagoni", .012)
    # Kesselrückwand mit Armaturen
    yb = -4.26
    a.flat([(x, yb, z) for x, z in R0], "dampf_kessel", n=(0, -1, 0))
    for x, z in [(p[0] * .93, 2.5 + (p[1] - 2.5) * .94) for p in dense(prof(1, 1.7), .22)]:
        zylinder(i, (x, yb, z), (x, yb - .018, z), .016, "dampf_kessel", 8)
    ft = rounded([(-.30, 1.98), (.30, 1.98), (.30, 2.28), (.18, 2.40), (-.18, 2.40), (-.30, 2.28)], .06)
    extrude(i, grow(ft, .05), yb - .05, yb, "dampf_schwarz", None, .008, holes=[ft])
    i.flat([(x, yb - .006, z) for x, z in ft], "feuer_glut", n=(0, -1, 0))
    for sg in (-1, 1):                                                  # Feuertür zweiteilig
        q = Netz()
        h = [(x, z - 2.18) for x, z in ft if x * sg >= -.001] + ([(0, .22), (0, -.20)] if sg > 0 else [(0, -.20), (0, .22)])
        h = sorted(h, key=lambda p: math.atan2(p[1], p[0] - sg * .15))
        extrude(q, [(x - sg * .30, z) for x, z in h], -.03, 0, "dampf_schwarz", None, .006)
        q.rbox((-sg * .24, -.05, 0), (.03, .04, .14), "zug_blank", .01)
        F.teil(f"feuer_{'r' if sg > 0 else 'l'}", q, at(sg * .30, yb - .052, 2.18), art="dreh", grad=-105 * sg if False else 105 * sg, text="Feuertür öffnen")
    for x, z, r, w in ((-.22, 3.42, .13, .7), (.14, 3.45, .11, .5), (.42, 3.30, .085, .35), (-.52, 3.28, .085, .6)):
        manometer(i, (x, yb - .10, z), r, wert=w)
        rohr(i, [(x, yb - .07, z - r), (x, yb - .06, z - r - .10), (x * .6, yb - .04, 3.02)], .010)
    for x in (-.50, .50):                                               # Wasserstände
        zylinder(i, (x, yb - .09, 2.62), (x, yb - .09, 2.98), .014, "glas_klar", 12)
        zylinder(i, (x, yb - .09, 2.62), (x, yb - .09, 2.80), .010, "zug_wasser", 10)
        for z in (2.60, 3.0):
            i.rbox((x, yb - .06, z), (.055, .12, .055), "messing", .010)
            i.tube([(x, yb - .10, z), (x + .09, yb - .13, z)], .010, "zug_hahn_rot", 8)
    rohr(i, [(-.85, yb - .05, 3.05), (-.3, yb - .06, 3.08), (.3, yb - .06, 3.08), (.85, yb - .05, 3.05)], .035, "messing", 14)
    for k, x in enumerate((-.70, -.42, -.15, .15, .42, .70)):            # Armaturenstutzen mit Handrädern
        zylinder(i, (x, yb - .06, 3.08), (x, yb - .17, 3.10), .018, "messing", 10)
        handrad(i, (x, yb - .19, 3.10), .055, None, "zug_hahn_rot" if k % 2 else "zug_schwarz")
        rohr(i, [(x, yb - .05, 3.06), (x, yb - .045, 2.55), (x * 1.55, yb - .04, 2.35), (x * 1.55, yb - .04, 1.70)], .014)
    # Regler, Steuerrad, Bremse (rechts)
    q = Netz()
    q.tube([(0, 0, 0), (.02, -.04, -.22), (.05, -.10, -.42)], .018, "zug_blank", 10)
    zylinder(q, (.05, -.10, -.42), (.06, -.115, -.55), .022, "zug_mahagoni", 12)
    q.rbox((0, 0, 0), (.09, .06, .09), "messing", .015)
    F.B.put("hebel_fahr_a", q, at(.30, yb - .20, 3.20), local=True)
    i.rbox((1.02, -4.75, 2.05), (.14, .30, .85), "dampf_schwarz", .02)
    zylinder(i, (1.02, -4.90, 2.40), (1.02, -5.02, 2.40), .03, "zug_blank", 12)
    handrad(i, (1.02, -5.03, 2.40), .19, None, "zug_blank")
    q = Netz()
    q.tube([(0, 0, 0), (0, -.10, .02), (0, -.22, .03)], .014, "messing", 10)
    zylinder(q, (0, -.22, -.01), (0, -.22, .08), .018, "zug_mahagoni", 12)
    F.B.put("hebel_brems_a", q, at(1.12, -4.55, 2.78), local=True)
    zylinder(i, (1.12, -4.55, 2.45), (1.12, -4.55, 2.77), .05, "messing", 18, .006)
    q = Netz()                                                          # Pfeifenzug
    q.tube([(0, 0, 0), (0, 0, -.22)], .006, "messing", 6)
    q.tube([(-.04, 0, -.22), (0, 0, -.25), (.04, 0, -.22)], .012, "zug_mahagoni", 8)
    F.teil("pfeife", q, at(.70, -4.75, 3.62), art="zug", weg=-.05, text="Pfeife ziehen")
    for sg in (-1, 1):                                                  # Sitze
        zylinder(i, (sg * 1.02, -5.45, zf), (sg * 1.02, -5.45, 2.12), .04, "dampf_schwarz", 14)
        q = Netz()
        cloth(q, capsule(-.17, .0, .17, .0, .08, .08), .36, "polster_leder", .03)
        i.add(q, at(sg * 1.02, -5.45, 2.17))
        q = Netz()
        cloth(q, capsule(0, 0, -.04, .24, .05, .05), .36, "polster_leder", .025)
        i.add(q, at(sg * 1.02, -5.68, 2.36))
        F.wand(sg * .84, -5.65, zf, sg * 1.2, -5.25, 2.2)
    F.sitz(1.02, -5.45, 2.17, 0, "fahrer")
    F.sitz(-1.02, -5.45, 2.17, 0, "gast")
    F.lampe(0, -5.2, 3.6, .55, 3.0)
    F.A["feuer"] = [0, yb - .35, 2.2]
    i.revolve([(.05, 0), (.07, -.04), (.075, -.10)], "messing", 20, "z", (0, -5.2, 3.92))
    i.revolve([(1e-4, -.12), (.045, -.10), (.05, -.05)], "zug_lichtband", 16, "z", (0, -5.2, 3.92))
    return F


def tender():
    L = 9.0
    F = Fahrzeug("tender", "Tender 34 X", L, art="wagen", vmax=120, masse=70, kraft=0, leistung=0)
    a, u, i = F.z("aussen"), F.z("unten"), F.z("innen")
    yv, yh = 4.05, -3.85
    W = 1.46
    s = Schnitt([(0, 3.10), (1.36, 3.10, 0), (W, 2.98, .06), (W, 1.42, 0), (W - .10, 1.30, .08), (0, 1.30)])
    K = Kasten(s, yh, yv, dict(r=.12), dict(r=.12))
    P = lambda k: [(x, y) for x, y in rrect(-W + k, yh + k, W - k, yv - k, .14, 5)]
    # Wasserkasten: Seiten, Boden, Rand; oben offen für die Kohle
    r0 = P(0)
    a.loft([[(x, y, 1.36) for x, y in r0], [(x, y, 2.98) for x, y in r0]], "dampf_gruen", True, False)
    a.loft([[(x, y, 2.98) for x, y in r0], [(x, y, 3.03) for x, y in P(-.02)], [(x, y, 3.08) for x, y in P(-.02)], [(x, y, 3.10) for x, y in P(.02)]], "dampf_schwarz", False, False)
    # Kohlenkasten vorn 4.0 ... -0.7, dahinter Deck mit Einfüllöffnung
    yk = -.7
    a.flat([(-W + .05, yh + .05, 3.06), (W - .05, yh + .05, 3.06), (W - .05, yk, 3.06), (-W + .05, yk, 3.06)], "zug_riffel", n=(0, 0, 1))
    for sg in (-1, 1):                                                  # Schräge Aufsatzwände
        a.flat([(sg * (W - .02), yk, 3.08), (sg * (W - .02), yv - .1, 3.08), (sg * (W - .16), yv - .1, 3.52), (sg * (W - .16), yk, 3.52)], "dampf_gruen", n=(sg, 0, .3))
        a.flat([(sg * (W - .05), yk, 3.08), (sg * (W - .05), yv - .1, 3.08), (sg * (W - .19), yv - .1, 3.52), (sg * (W - .19), yk, 3.52)], "dampf_schwarz", n=(-sg, 0, -.3))
        a.tube([(sg * (W - .175), yk, 3.53), (sg * (W - .175), yv - .1, 3.53)], .022, "dampf_schwarz", 8)
    a.rbox((0, yk, 3.29), (2.62, .03, .48), "dampf_schwarz", .004)
    # Kohle: gewölbter Haufen plus einzelne Brocken
    r = np.random.default_rng(11)
    nx, ny = 34, 56
    xs, ys = np.linspace(-1.36, 1.36, nx), np.linspace(yk + .02, yv - .12, ny)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    H = 3.12 + .50 * (1 - (X / 1.36) ** 2) * np.clip((yv + .5 - Y) / 2.6, .15, 1) + r.normal(0, .035, X.shape)
    a.grid(np.stack([X, Y, H], 2), "kohle", flip=False)
    if a.N[-1][len(a.N[-1]) // 2][2] < 0:
        a.N[-1], a.F[-1] = -a.N[-1], a.F[-1][:, ::-1]
    for k in range(420):
        x, y = r.uniform(-1.28, 1.28), r.uniform(yk + .1, yv - .2)
        ix, iy = min(nx - 1, int((x + 1.36) / 2.72 * (nx - 1) + .5)), min(ny - 1, int((y - ys[0]) / (ys[-1] - ys[0]) * (ny - 1) + .5))
        g = r.uniform(.05, .13)
        o = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float) * g * r.uniform(.6, 1.15, (6, 1))
        q = Netz()
        for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
            q.flat([tuple(o[j]) for j in f], "kohle", n=o[list(f)].mean(0))
        a.add(q, at(x, y, H[ix, iy] + g * .2, r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)))
    # Vorderwand zum Führerstand: Kohlentür, Schaufel, Werkzeugkasten
    a.rbox((0, yv + .02, 2.0), (1.0, .03, .9), "dampf_schwarz", .005)
    a.rbox((0, yv + .045, 1.74), (.72, .03, .36), "zug_dunkel", .004)
    for k in range(60):
        x, z = r.uniform(-.32, .32), r.uniform(1.58, 1.80)
        a.add(Netz().rbox((0, 0, 0), (.09, .08, .07), "kohle", .012, 1), at(x, yv + .06 + (1.8 - z) * .5, z - .02, *r.uniform(0, 6, 3)))
    a.rbox((0, yv + .22, 1.57), (2.4, .50, .04), "zug_riffel", .004)
    F.wand(-1.4, yv - .1, 1.37, 1.4, yv + .48, 1.60)
    for sg in (-1, 1):
        a.rbox((sg * 1.05, yv + .14, 2.3), (.62, .26, 1.5), "dampf_gruen", .02)
        a.rbox((sg * 1.05, yv + .275, 2.3), (.50, .012, 1.3), "dampf_schwarz", .004)
        a.rbox((sg * .84, yv + .285, 2.3), (.03, .02, .12), "messing", .006)
        F.wand(sg * .74, yv - .1, 1.6, sg * 1.42, yv + .28, 3.2)
    F.wand(-W, yh, 1.3, W, yv, 3.1)
    q = Netz()                                                          # Kohlenschaufel
    q.tube([(0, 0, 0), (0, 0, .95)], .016, "zug_mahagoni", 10)
    q.tube([(-.06, 0, 1.0), (0, 0, .94), (.06, 0, 1.0)], .012, "zug_schwarz", 8)
    q.rbox((0, .015, -.16), (.26, .02, .34), "zug_dg_hell", .006)
    F.teil("schaufel", q, at(.52, yv + .12, 1.92, .1, .12), art="kohle", text="Kohle schaufeln")
    # Deck: Einfülldeckel, Leiter, Griffe, Beschriftung
    a.revolve([(.34, 3.06), None, (.34, 3.20), (.32, 3.22), None, (.36, 3.22), (.36, 3.25), (.28, 3.28), (1e-4, 3.30)], "dampf_schwarz", 36, "z", (0, -2.4, 0))
    a.tube([(-.30, -2.05, 3.30), (0, -2.02, 3.34), (.30, -2.05, 3.30)], .014, "zug_blank", 8)
    for sg in (-1, 1):
        a.tube([(sg * .55, yh - .10, 1.0), (sg * .55, yh - .10, 3.30), (sg * .55, yh + .12, 3.40), (sg * .55, yh + .25, 3.10)], .016, "zug_griff", 10)
        griff(a, (sg * W, yv - .10, 1.7), (sg * W, yv - .10, 2.9), (sg, 0, 0), ab=.06)
        l1, l2 = K.seite(-3.55, 1.55, 3.75, 2.85, .10, sg), K.seite(-3.525, 1.575, 3.725, 2.825, .09, sg)
        for y0, z0, y1, z1 in ((-3.55, 1.55, 3.75, 1.572), (-3.55, 2.828, 3.75, 2.85), (-3.55, 1.55, -3.528, 2.85), (3.728, 1.55, 3.75, 2.85)):
            a.rbox((sg * (W + .001), (y0 + y1) / 2, (z0 + z1) / 2), (.006, y1 - y0, z1 - z0), "messing", .001, 1)
        T = at(sg * (W + .002), 0, 2.02, HALF * sg)
        text(a, "ORIENT ÉTOILE", "BebasNeue", .52, "schrift_messing", T, .0, "c", .10)
        for z in (1.46, 2.92):
            bolts(a, [(sg * (W - .001), y, z) for y in np.arange(yh + .2, yv, .16)], (sg, 0, 0), .011, "dampf_gruen", .007)
        for x in np.arange(yh + .4, yv, 1.25):
            pass
    for k in range(7):
        a.tube([(-.55, yh - .10, 1.1 + k * .30), (.55, yh - .10, 1.1 + k * .30)], .012, "zug_griff", 8)
    # Rahmen und Drehgestelle
    for sg in (-1, 1):
        balken(u, (sg * 1.05, yh, 1.22), (sg * 1.05, yv, 1.22), .10, .24, "dampf_rot", form="U")
        trittstufen(u, sg * 1.46, yv - .25, (1.10, .78, .46), sg, .40, .20)
    u.rbox((0, yh - .02, 1.08), (2.66, .08, .46), "dampf_rot", .012)
    for x in (-.875, .875):
        puffer(u, x, yh - .05, 1.05, -1)
    haken(u, yh - .05, 1.03, -1)
    for x in (-1.05, 1.05):
        zylinder(a, (x, yh - .02, 1.52), (x, yh - .16, 1.52), .10, "dampf_schwarz", 24, .01)
        lampe_rund(a, (x, yh - .16, 1.52), .085, -1, "zug_licht_rot", "messing")
        F.scheinwerfer((x, yh - .18, 1.52), -1, "rot")
    zylinder(u, (0, yv, 1.05), (0, yv + .55, 1.05), .07, "zug_dg", 16)
    for sg in (-1, 1):
        u.tube([(sg * .35, yv, 1.0), (sg * .35, yv + .25, .75), (sg * .35, yv + .55, .95)], .035, "schlauch_zug", 10)
    lr = laufrad(.50).mesh("laufrad")
    g = Netz()
    for sg in (-1, 1):
        wange(g, rounded([(-1.35, .50), (-1.35, .72), (-.7, .92), (.7, .92), (1.35, .72), (1.35, .50), (1.1, .50), (.9, .62), (.3, .40), (-.3, .40), (-.9, .62), (-1.1, .50)], .06), sg * .92, sg * 1.0, "dampf_schwarz", .006)
        for y in (-1.05, 1.05):
            achslager(g, sg * .96, y, .50, sg, "dampf_schwarz")
        for k in range(7):
            g.rbox((sg * 1.04, 0, .66 - k * .022), (.09, 1.2 - k * .14, .018), "zug_feder", .004)
    g.rbox((0, 0, .85), (1.9, .4, .18), "dampf_schwarz", .02)
    g = g.mesh("dg")
    for y in (2.25, -2.15):
        F.gestell(y, g, (-1.05, 1.05), .50, lr)
    return F


MODELLE = {"dampflok": dampflok, "tender": tender}
