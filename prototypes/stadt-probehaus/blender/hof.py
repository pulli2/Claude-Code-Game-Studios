"""Außenanlage hinter dem Probehaus: Mauern, Zaun mit Tor, Laube, Schuppen, Pumpe, Schaukel, Tonnen, Beete.

Gleiche Koordinaten wie das Haus (Rückwand bei y = 12, Hof nach hinten). Bewegliche Teile über den Objektnamen:
dreh (Hochachse), zug (nach vorn), kipp (Querachse), pendel (Schaukel), schirm (Stoff falten).
"""
import math
import random

from mathutils import Matrix

from house import House, T, piece, put_window, void_box
from kit import *  # noqa: F403

Y0, Y1, XL, XR = 12.0, 27.0, 0.0, 14.6     # Hofgrenzen
YF = 18.6                                 # Zaun zwischen Pflaster und Garten
GATE = (6.85, 8.0)


def wall(b, x0, y0, x1, y1, h, pier=3.0):
    """Hofmauer mit Pfeilern, Sockel und Abdeckplatten (achsparallel)."""
    along = 0 if x1 - x0 > y1 - y0 else 1
    b.box(x0, y0, -.3, x1, y1, h, "hofmauer")
    c0, c1 = (x0, x1) if along == 0 else (y0, y1)
    n = max(1, round((c1 - c0) / pier))
    for i in range(n + 1):
        c = c0 + (c1 - c0) * i / n
        c = min(max(c, c0 + .22), c1 - .22)
        q = (c - .22, y0 - .07, c + .22, y1 + .07) if along == 0 else (x0 - .07, c - .22, x1 + .07, c + .22)
        b.box(q[0], q[1], -.3, q[2], q[3], h + .02, "hofmauer")
        b.box(q[0] - .05, q[1] - .05, h + .02, q[2] + .05, q[3] + .05, h + .12, "granit")
    m = max(1, round((c1 - c0) / .9))
    for i in range(m):
        a, c = c0 + (c1 - c0) * i / m + .004, c0 + (c1 - c0) * (i + 1) / m - .004
        b.box(*((a, y0 - .05, h, c, y1 + .05, h + .065) if along == 0 else (x0 - .05, a, h, x1 + .05, c, h + .065)), "granit")


def gate_leaf(w, h):
    """Schmiedeeiserner Torflügel mit geschwungener Oberkante, Ursprung am Band unten."""
    b, m = MeshBuilder(), "schmiedeeisen"
    top = lambda x: h + .22 * math.sin(math.pi / 2 * x / w)
    b.box(0, -.018, 0, .036, .018, top(0), m)
    b.box(w - .036, -.018, 0, w, .018, top(w), m)
    for z in (.0, .36, h - .16):
        b.box(.03, -.014, z, w - .03, .014, z + .028, m)
    b.tube([(w * i / 14, 0, top(w * i / 14)) for i in range(15)], .015, m, 8)
    n = round(w / .11)
    for i in range(1, n):
        x = w * i / n
        b.box(x - .007, -.007, .02, x + .007, .007, top(x) + .02, m)
        b.lathe([(.007, top(x) + .02), (.020, top(x) + .045), (.0005, top(x) + .13)], x, 0, m, 8)
    for s in (-1, 1):
        pts = scroll(w / 2 + s * w * .23, .20, w * .15, 1.3, 0 if s < 0 else math.pi, s, 22)
        b.tube([(q[0], 0, q[1]) for q in pts], .007, m, 6)
    b.box(w - .09, -.03, .98, w - .03, .03, 1.12, m)
    for s in (-1, 1):
        b.tube([(w - .06, s * .03, 1.07), (w - .06, s * .065, 1.07), (w - .15, s * .065, 1.065)], .008, "messing", 8)
    return b


def plank_door(w, h, mat="bretter", brace=1):
    """Brettertür mit Querhölzern, Strebe, Bändern und Griff. Ursprung am Band unten."""
    b, n = MeshBuilder(), round(w / .14)
    for i in range(n):
        b.box(w * i / n + .003, 0, 0, w * (i + 1) / n - .003, .024, h, mat)
    for z in (.18, h - .30):
        b.box(.02, .024, z, w - .02, .048, z + .12, mat)
        b.box(-.01, -.008, z + .035, w * .62, 0, z + .080, "schmiedeeisen")
        b.lathe([(.012, z), (.012, z + .12)], -.004, -.004, "schmiedeeisen", 10)
    a, c = (.06, w - .06) if brace > 0 else (w - .06, .06)
    b.prism([(a - .05, .30), (a + .05, .30), (c + .05, h - .30), (c - .05, h - .30)][::1 if brace > 0 else -1], [], -.024, -.046, front(), mat)
    b.tube([(w - .07, 0, h * .46), (w - .07, -.045, h * .46 + .01), (w - .07, -.045, h * .46 + .14), (w - .07, 0, h * .46 + .15)], .008, "schmiedeeisen", 8)
    return b


def shed(H):
    """Geräteschuppen: Holzständer, Bretter, Satteldach mit Ziegeln, Fenster, Werkbank."""
    x0, y0, x1, y1, h, r = .55, 23.7, 3.55, 26.65, 2.12, .85
    xm, t = (x0 + x1) / 2, .03
    b = MeshBuilder()
    b.box(x0 - .08, y0 - .08, -.3, x1 + .08, y1 + .08, .04, "granit")
    b.box(x0 + t, y0 + t, .04, x1 - t, y1 - t, .062, "bretter_boden")
    gab = [(x0, .04), (x1, .04), (x1, h), (xm, h + r), (x0, h)]
    door = (xm - .72, xm + .72, 2.02)
    b.prism([(x0, .04), (door[0], .04), (door[0], door[2]), (door[1], door[2]), (door[1], .04)] + gab[1:], [], -y0, -y0 - t, front(), "bretter")
    b.prism(gab, [], -y1 + t, -y1, front(), "bretter")
    b.prism([(y0 + t, .04), (y1 - t, .04), (y1 - t, h), (y0 + t, h)], [], x0, x0 + t, side(), "bretter")
    b.prism([(y0 + t, .04), (y1 - t, .04), (y1 - t, h), (y0 + t, h)], [rect(24.55, 1.02, 25.75, 1.82)], x1 - t, x1, side(), "bretter")
    n = round((x1 - x0) / .14)
    for y, d in ((y0 - .012, 1), (y1, 1)):               # Deckleisten
        for i in range(n + 1):
            x = min(max(x0 + i * (x1 - x0) / n, x0 + .01), x1 - .01)
            zb = door[2] + .1 if d and y < y0 and door[0] - .09 < x < door[1] + .09 else .04
            b.box(x - .016, y, zb, x + .016, y + .012, h + r * (1 - abs(x - xm) / (x1 - xm)) - .02, "bretter")
    m = round((y1 - y0) / .14)
    for x in (x0 - .012, x1):
        for i in range(m + 1):
            y = min(max(y0 + i * (y1 - y0) / m, y0 + .01), y1 - .01)
            spans = [(.04, h)] if x < x0 or not 24.5 < y < 25.8 else [(.04, .97), (1.87, h)]
            for a, c in spans:
                b.box(x, y - .016, a, x + .012, y + .016, c, "bretter")
    for x in (x0 + t, x1 - t - .09):                      # Ständerwerk innen
        for y in (y0 + t, 24.42, 25.79, y1 - t - .09):
            b.box(x, y, .06, x + .09, y + .09, h - .02, "kantholz")
        b.box(x, y0 + t, h - .10, x + .09, y1 - t, h, "kantholz")
    for y in (y0 + t, (y0 + y1) / 2, y1 - t - .08):
        b.box(x0 + t, y, h - .1, x1 - t, y + .08, h + .02, "kantholz")
        b.box(xm - .04, y, h, xm + .04, y + .08, h + r - .06, "kantholz")
    s = r / (x1 - xm)
    for y in [y0 - .25 + i * (y1 - y0 + .42) / 5 for i in range(6)]:
        for d in (-1, 1):
            b.prism([(xm, h + r - .10), (xm + d * (x1 - xm + .28), h - .28 * s - .10), (xm + d * (x1 - xm + .28), h - .28 * s), (xm, h + r)][::d], [],
                    -y, -y - .08, front(), "kantholz")
    b.box(xm - .05, y0 - .3, h + r - .16, xm + .05, y1 + .3, h + r - .02, "kantholz")
    ya, yb = y0 - .32, y1 + .32
    for d in (-1, 1):                                     # Dachflächen: Schalung, darauf Ziegel
        for a, c, mt in ((0, .022, "bretter"), (.022, .07, "dachziegel")):
            q = [(xm, h + r + a), (xm + d * (x1 - xm + .34), h - .34 * s + a), (xm + d * (x1 - xm + .34), h - .34 * s + c), (xm, h + r + c)]
            b.prism(q[::d], [], -ya, -yb, front(), mt)
        for y in (ya - .025, yb):
            q = [(xm, h + r - .10), (xm + d * (x1 - xm + .36), h - .36 * s - .10), (xm + d * (x1 - xm + .36), h - .36 * s + .06), (xm, h + r + .06)]
            b.prism(q[::d], [], -y, -y - .025, front(), "kantholz")
    k = 9
    for i in range(k):                                    # Firstziegel
        a = ya + (yb - ya) * i / k
        b.prism([(xm + .11 * math.cos(q), h + r + .05 + .09 * math.sin(q)) for q in [math.pi * j / 8 for j in range(9)]], [],
                -a, -(a + (yb - ya) / k + .02), front(), "terrakotta")
    for a, c in ((door[0] - .09, door[0]), (door[1], door[1] + .09)):
        b.box(a, y0 - .03, .04, c, y0 + .05, door[2] + .09, "kantholz")
    b.box(door[0] - .09, y0 - .03, door[2], door[1] + .09, y0 + .05, door[2] + .09, "kantholz")
    H.put(to_mesh(b, "schuppen", .003))
    b = MeshBuilder()                                     # Fenster in der Ostwand
    for q in ((24.5, 24.56), (25.12, 25.18), (25.74, 25.80)):
        b.box(x1 - .05, q[0], .97, x1 + .03, q[1], 1.87, "lack_weiss")
    for z in (.97, 1.81):
        b.box(x1 - .05, 24.5, z, x1 + .03, 25.8, z + .06, "lack_weiss")
    b.box(x1 - .02, 24.5, 1.0, x1 - .014, 25.8, 1.85, "glas")
    b.box(x1 - .02, 24.42, .93, x1 + .09, 25.88, .97, "kantholz")
    H.put(to_mesh(b, "schuppenfenster", .002))
    H.put(to_mesh(plank_door(.71, 1.97), "schuppentuer_l", .002), door[0] + .008, y0 - .002, .045, move=("dreh", -105))
    H.put(to_mesh(mirror_x(plank_door(.71, 1.97)), "schuppentuer_r", .002), door[1] - .008, y0 - .002, .045, move=("dreh", 105))
    b = MeshBuilder()                                     # Werkbank an der Rückwand, Regal links
    wy = y1 - t - .10
    for i in range(4):
        b.box(1.05, wy - .62 + i * .155, .82, 3.3, wy - .62 + (i + 1) * .155 - .004, .87, "kantholz")
    for x in (1.10, 2.14, 3.17):
        b.box(x, wy - .58, .06, x + .08, wy - .50, .82, "kantholz")
        b.box(x, wy - .10, .06, x + .08, wy - .02, .82, "kantholz")
        b.box(x, wy - .5, .70, x + .08, wy - .1, .82, "kantholz")
    b.box(1.1, wy - .57, .20, 3.25, wy - .04, .235, "kantholz")
    b.box(1.05, wy - .02, 1.05, 3.3, wy, 1.75, "kantholz")
    for z in (.45, .95, 1.45):
        b.box(x0 + .12, 24.6, z, x0 + .44, 26.0, z + .028, "kantholz")
    for y in (24.6, 25.96):
        b.box(x0 + .12, y, .06, x0 + .44, y + .04, 1.75, "kantholz")
    H.put(to_mesh(b, "werkbank", .003))
    for x in (1.2, 2.24):
        H.put(piece("werkbanklade", lambda: drawer(.9, .15, .48, "kantholz"), .002), x, wy - .59, .665, move=("zug", 30))


def mirror_x(b):
    b.v = [(-p[0], p[1], p[2]) for p in b.v]
    b.f = [f[::-1] for f in b.f]
    return b


def pump(H):
    """Schwengelpumpe mit Steintrog; Pumpe schaut nach -y, Schwengel kippt."""
    b, m = MeshBuilder(), "gusseisen"
    b.lathe([(.19, 0), (.19, .03), (.12, .05), (.095, .10), (.085, .14), (.085, .66), (.105, .68), (.105, .71), (.085, .73), (.10, .80), (.115, .98),
             (.12, 1.02), (.10, 1.05), (.06, 1.11), (.03, 1.14), (.035, 1.17), (.0005, 1.20)], 0, 0, m, 28)
    b.tube([(0, -.07, .86), (0, -.20, .88), (0, -.30, .86), (0, -.345, .80), (0, -.35, .74)], .036, m, 14)
    for s in (-1, 1):
        b.box(s * .032 - .008, .06, .98, s * .032 + .008, .21, 1.10, m)
    H.put(to_mesh(b, "pumpe", .002), 13.45, 16.0, 0, -math.pi / 2)
    b = MeshBuilder()
    b.box(-.014, -.14, -.018, .014, .30, .018, m)
    b.tube([(0, .28, 0), (0, .50, -.10), (0, .66, -.30), (0, .72, -.52)], .015, m, 10)
    b.lathe([(.020, -.60), (.026, -.57), (.024, -.50), (.016, -.48)], 0, .725, m, 12)
    b.tube([(0, -.13, 0), (0, -.13, .06)], .012, m, 8)
    H.put(to_mesh(b, "schwengel", .002), 13.45 + .17, 16.0, 1.06, -math.pi / 2, move=("kipp", 26))
    b = MeshBuilder()
    x0, x1, y0, y1, t = 12.05, 13.22, 15.70, 16.30, .09
    out, inn = rect(x0, y0, x1, y1), rect(x0 + t, y0 + t, x1 - t, y1 - t)
    b.prism(out, [inn], .12, .52, plan(), "granit")
    b.box(x0 + .01, y0 + .01, .10, x1 - .01, y1 - .01, .18, "granit")
    for x in (x0 + .12, x1 - .30):
        b.box(x, y0 + .06, -.05, x + .18, y1 - .06, .12, "granit")
    H.put(to_mesh(b, "trog", .014))
    b = MeshBuilder()
    b.face([(p[0], p[1], .43) for p in inn], "wasser", sheet=True)
    H.put(to_mesh(b, "trogwasser"))


def swing(H):
    """Schaukelgestell mit Brett an Seilen."""
    b, y, zt = MeshBuilder(), 21.0, 2.30
    b.box(1.35, y - .06, zt - .06, 4.35, y + .06, zt + .08, "kantholz")
    for x in (1.5, 4.12):
        for s in (-1, 1):
            b.prism([(y + s * .03 - .045, zt), (y + s * .03 + .045, zt), (y + s * .72 + .045, -.2), (y + s * .72 - .045, -.2)], [], x, x + .09, side(), "kantholz")
        b.box(x + .005, y - .50, .62, x + .085, y + .50, .71, "kantholz")
    for s in (-1, 1):
        X = 2.85 + s * .24
        b.tube([(X, y, zt - .05), (X, y, zt - .09)], .010, "schmiedeeisen", 8)
    H.put(to_mesh(b, "schaukelgestell", .005))
    b, L = MeshBuilder(), 1.76
    for s in (-1, 1):
        b.tube([(s * .24, 0, 0), (s * .24, 0, -L + .04), (s * .225, 0, -L - .035)], .011, "seil", 8)
    b.box(-.29, -.11, -L - .03, .29, .11, -L, "kantholz")
    H.put(to_mesh(b, "schaukelbrett", .004), 2.85, y, zt - .09, move=("pendel", 34))


def bin_body(mat):
    b = MeshBuilder()
    R = lambda x, y, z, cy=0.0: ellipse_ring(0, cy, x, y, z, 7.0, 36)
    loft(b, [R(.21, .24, .05, .02), R(.225, .255, .07, .02), R(.275, .335, .90), R(.292, .352, .905), R(.292, .352, .965), R(.27, .33, .965),
             R(.265, .325, .90), R(.20, .24, .12, .02)], mat)
    for s in (-1, 1):
        w = MeshBuilder()
        w.lathe([(.03, -.025), (.095, -.025), (.10, -.015), (.10, .015), (.095, .025), (.03, .025)], 0, 0, "gummi", 24)
        b.add(w, Matrix.Translation((s * .255, .27, .10)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    b.tube([(-.25, .27, .10), (.25, .27, .10)], .012, "zink", 8)
    b.tube([(-.22, .35, .93), (-.22, .41, .97), (.22, .41, .97), (.22, .35, .93)], .015, mat, 10)
    b.box(-.12, -.338, .55, .12, -.29, .72, mat)
    return b


def bin_lid(mat):
    b = MeshBuilder()
    R = lambda x, y, z: ellipse_ring(0, -.35, x, y, z, 7.0, 36)
    loft(b, [R(.30, .365, -.02), R(.305, .37, .02), R(.295, .36, .045), R(.24, .30, .075), R(.10, .12, .085)], mat, cap0=True)
    b.box(-.10, -.755, -.012, .10, -.70, .012, mat)
    return b


def bins(H):
    """Müllhäuschen aus Latten mit drei Türen und drei Tonnen."""
    x0, x1, y0, y1, h = 10.75, 14.25, 12.10, 13.08, 1.28
    b = MeshBuilder()
    b.box(x0 - .04, y0, -.1, x1 + .04, y1 + .04, .012, "granit")
    n = 3
    p = (x1 - x0) / n
    for i in range(n + 1):
        x = x0 + i * p
        for y in (y0 + .02, y1 - .08):
            b.box(x - .04, y, 0, x + .04, y + .08, h + .06, "kantholz")
            b.prism([(x - .055, h + .06), (x + .055, h + .06), (x, h + .11)], [], -y + .015, -y - .095, front(), "zink")
    for x in (x0, x1):
        for k in range(9):
            b.box(x - .012, y0 + .1, .06 + k * .135, x + .012, y1 - .08, .06 + k * .135 + .105, "bretter")
        b.box(x - .03, y0 + .1, h - .02, x + .03, y1 - .08, h + .03, "kantholz")
    H.put(to_mesh(b, "muellhaus", .003))
    w = p - .10

    def leaf():
        d = MeshBuilder()
        for a in (0, w - .07):
            d.box(a, 0, .03, a + .07, .03, h, "kantholz")
        for z in (.10, h - .14):
            d.box(.07, .004, z, w - .07, .028, z + .08, "kantholz")
        m = round(w / .115)
        for i in range(m):
            d.box(w * i / m + .006, .03, .05, w * (i + 1) / m - .006, .048, h - .02, "bretter")
        for z in (.12, h - .12):
            d.box(-.02, .048, z, w * .5, .054, z + .035, "schmiedeeisen")
        d.tube([(w - .035, .048, .70), (w - .035, .09, .70), (w - .035, .09, .82), (w - .035, .048, .82)], .007, "schmiedeeisen", 8)
        return d
    for i in range(n):
        H.put(piece("muelltuer", leaf, .002), x0 + i * p + .05, y1 - .05, 0, move=("dreh", 110))
    for i, m in enumerate(("tonne_blau", "tonne_schwarz", "tonne_braun")):
        X, Y = x0 + (i + .5) * p, 12.62
        H.put(to_mesh(bin_body(m), "tonne_" + m, .0), X, Y, .015, math.pi)
        H.put(to_mesh(bin_lid(m), "tonnendeckel_" + m, .0), X, Y - .36, .985, math.pi, move=("kipp", -105))


def pergola(H):
    b, x0, x1, y1, z = MeshBuilder(), .75, 5.95, 15.5, 2.55
    for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
        b.box(x - .06, y1 - .06, .05, x + .06, y1 + .06, z, "kantholz")
        b.box(x - .10, y1 - .10, -.05, x + .10, y1 + .10, .06, "granit")
        for s in (-1, 1):
            if x0 < x + s * .5 < x1:
                b.prism([(x + s * .05, z - .58), (x + s * .05, z - .46), (x + s * .46, z - .02), (x + s * .56, z - .02)][::s], [], -y1 + .035, -y1 - .035, front(), "kantholz")
    b.box(x0 - .25, y1 - .05, z, x1 + .25, y1 + .05, z + .18, "kantholz")
    b.box(x0 - .1, Y0, z, x1 + .1, Y0 + .07, z + .18, "kantholz")
    n = 11
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        b.prism([(Y0 + .02, z + .18), (y1 + .42, z + .18), (y1 + .52, z + .25), (y1 + .52, z + .32), (Y0 + .02, z + .32)], [], x - .03, x + .03, side(), "kantholz")
    for y in (12.7, 13.5, 14.3, 15.1, 15.8):
        b.box(x0 - .2, y - .018, z + .32, x1 + .2, y + .018, z + .36, "kantholz")
    H.put(to_mesh(b, "laube", .004))


def beds(H):
    """Hochbeete, eines als Frühbeet mit Glasdeckeln; Beeteinfassungen, Kiesweg, Feuerplatz."""
    b = MeshBuilder()
    for y0 in (22.9, 25.1):
        x0, x1, y1, h = 11.35, 14.15, y0 + 1.05, .52
        for k in range(3):
            z = k * .165
            for q in ((x0, y0, x1, y0 + .045), (x0, y1 - .045, x1, y1), (x0, y0 + .045, x0 + .045, y1 - .045), (x1 - .045, y0 + .045, x1, y1 - .045)):
                b.box(q[0], q[1], z + .003, q[2], q[3], z + .163, "kantholz")
        for x in (x0 + .045, (x0 + x1) / 2 - .04, x1 - .125):
            for y in (y0 + .045, y1 - .125):
                b.box(x, y, 0, x + .08, y + .08, h - .04, "kantholz")
        b.box(x0 + .04, y0 + .04, 0, x1 - .04, y1 - .04, h - .10, "erde")
        if y0 > 25:                                       # Frühbeetkasten mit schrägem Rand
            for x in (x0, (x0 + x1) / 2 - .02, x1 - .045):
                b.prism([(y0, h - .02), (y1, h - .02), (y1, h + .34), (y0, h + .12)], [], x, x + .045, side(), "kantholz")
            b.box(x0, y0, h - .02, x1, y0 + .045, h + .12, "kantholz")
            b.box(x0, y1 - .045, h - .02, x1, y1, h + .34, "kantholz")
    H.put(to_mesh(b, "hochbeete", .004))
    L = 1.05
    ang = math.atan2(.22, 1.05)

    def lid():
        d, w = MeshBuilder(), 1.36
        for a in (0, w / 2 - .02, w - .045):
            d.box(a, -L / math.cos(ang) - .03, 0, a + .045, 0, .035, "lack_weiss")
        for y in (-L / math.cos(ang) - .03, -.55, -.05):
            d.box(.045, y, .004, w - .045, y + .045, .033, "lack_weiss")
        d.box(.02, -L / math.cos(ang), .015, w - .02, -.02, .020, "glas")
        d.v = [(p[0], p[1] * math.cos(ang) - p[2] * math.sin(ang), p[1] * math.sin(ang) + p[2] * math.cos(ang)) for p in d.v]
        d.tube([(w / 2 - .06, -L - .03, -.20), (w / 2 - .06, -L - .065, -.20), (w / 2 + .06, -L - .065, -.20), (w / 2 + .06, -L - .03, -.20)], .007, "schmiedeeisen", 8)
        return d
    for x in (11.37, 12.77):
        H.put(piece("fruehbeetdeckel", lid, .002), x, 26.15, .865, move=("kipp", -62))

    r = random.Random(4)
    b = MeshBuilder()                                     # Kiesweg und Feuerplatz mit Pflastersteinkante
    cx, cy, R = 7.425, 24.2, 1.95
    b.box(6.75, YF - .1, -.2, 8.10, cy - R + .12, -.012, "kies")
    b.prism([(cx + R * math.cos(TAU * i / 40), cy + R * math.sin(TAU * i / 40)) for i in range(40)], [], -.2, -.010, plan(), "kies")
    b.box(3.55, 23.05, -.2, cx - 1.5, 23.75, -.011, "kies")
    b.box(1.3, 22.95, -.2, 3.56, 23.66, -.011, "kies")

    def stone(x, y, a):
        s = MeshBuilder()
        l, w, h = r.uniform(.085, .105), r.uniform(.05, .06), r.uniform(.022, .035)
        s.box(-l, -w, -.1, l, w, h, "kantstein")
        b.add(s, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a + r.uniform(-.06, .06), 4, "Z"))
    y = YF + .3
    while y < cy - R - .02:
        for x in (6.70, 8.15):
            stone(x, y, math.pi / 2)
        y += .205
    for i in range(62):
        a = TAU * i / 62
        x, y = cx + (R + .05) * math.cos(a), cy + (R + .05) * math.sin(a)
        if not (6.72 < x < 8.13 and y < cy) and not (x < cx and 23.0 < y < 23.78):
            stone(x, y, a + math.pi / 2)
    for x0, y0, x1, y1 in BEDS:                           # Pflanzbeete an den Mauern
        b.box(x0, y0, -.2, x1, y1, .015, "erde")
        for (a, c), (d, e) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            n = max(1, round(math.dist((a, c), (d, e)) / .205))
            for i in range(n):
                t = (i + .5) / n
                X, Y = a + (d - a) * t, c + (e - c) * t
                if .3 < X < 14.3 and Y < 26.8 and not (Y < YF + .3):
                    stone(X, Y, math.atan2(e - c, d - a))
    H.put(to_mesh(b, "wege", .006))


BEDS = ((.15, YF + .15, .95, 22.6), (13.65, YF + .15, 14.45, 22.4), (3.95, 26.25, 11.0, 27.0))


def parasol(H, x, y):
    b = MeshBuilder()
    b.lathe([(.26, 0), (.26, .05), (.20, .08), (.05, .10), (.035, .14), (.035, .32)], x, y, "granit", 28)
    b.lathe([(.021, .1), (.021, 2.52), (.03, 2.53), (.035, 2.57), (.0005, 2.63)], x, y, "eiche_dunkel", 14)
    b.tube([(x, y - .03, 1.25), (x, y - .085, 1.25), (x + .055, y - .085, 1.25)], .007, "messing", 8)
    H.put(to_mesh(b, "schirmstange", .002))
    c, R, d, n = MeshBuilder(), 1.42, .46, 8
    P = lambda k, t: (R * t * math.cos(TAU * k / n), R * t * math.sin(TAU * k / n), -d * t ** 1.25)
    for k in range(n):
        m = "markise_a" if k % 2 else "markise_b"
        for i in range(8):
            for j in range(4):
                q = []
                for (u, v) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    a, e, t = P(k, u / 8), P(k + 1, u / 8), v / 4
                    sag = .05 * (u / 8) ** 1.5 * math.sin(math.pi * t)
                    q.append((a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t, a[2] + (e[2] - a[2]) * t - sag))
                if i == 0:
                    q = [q[0], q[1], q[2]]
                c.face(q, m, sheet=True, smooth=True)
        a, e = P(k, 1), P(k + 1, 1)
        for j in range(4):
            u, v = j / 4, (j + 1) / 4
            p = lambda t, dz: (a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t, a[2] - .05 * math.sin(math.pi * t) - dz)
            c.face([p(u, 0), p(v, 0), p(v, .13), p(u, .13)], m, sheet=True)
        c.tube([P(k, t / 5) [:2] + (P(k, t / 5)[2] - .02,) for t in range(1, 6)], .007, "eiche_dunkel", 6)
    c.lathe([(.05, -.09), (.05, -.02), (.02, .0)], 0, 0, "eiche_dunkel", 12)
    H.put(to_mesh(c, "schirmstoff"), x, y, 2.50, move=("schirm", 100))


def rear_door(H):
    """Zweiflügelige Glastür vom Lager in den Hof."""
    x0, x1, h, y = 6.65, 8.15, 2.75, Y0
    b, m = MeshBuilder(), "lack_laden"
    for x in (x0, x1 - .07):
        b.box(x, y - .16, 0, x + .07, y - .05, h, m)
    b.box(x0, y - .16, h - .07, x1, y - .05, h, m)
    b.box(x0, y - .17, 2.24, x1, y - .04, 2.32, m)
    b.box(x0 + .06, y - .11, 2.3, x1 - .06, y - .104, h - .05, "glas")
    for i in (1, 2):
        x = x0 + (x1 - x0) * i / 3
        b.box(x - .014, y - .13, 2.3, x + .014, y - .08, h - .05, m)
    b.box(x0 - .1, y - T, -.2, x1 + .1, y + .30, 0, "granit")
    M = [(x1, 0), (x1, h), (x0, h), (x0, 0)]
    b.sweep(M, [(-o, d) for o, d in p_architrave(.14, .05)], lambda u, v, d: (u, y + d, v), "stuck")
    H.put(to_mesh(b, "hoftuerrahmen", .003))
    lf = lambda: panel_door(.675, 2.22, m, (.30,), glazed=1)
    H.put(piece("hoftuer_l", lf, .003), x1 - .072, y - .06, .01, math.pi, move=("dreh", -95))
    H.put(piece("hoftuer_r", lambda: mirror_x(lf()), .003), x0 + .072, y - .06, .01, math.pi, move=("dreh", 95))


def rear_trim(H, W, D, TOP, gaps=()):
    """Rückseite eines Hauses: Sockel, Gurtgesims, Traufkasten, Rinne und Fallrohr."""
    b = MeshBuilder()
    out = lambda u, v, d: (u, D + d, v)
    x = 0
    for a, c in list(gaps) + [(W, W)]:
        if a - x > .02:
            b.box(x, D - .01, -.2, a, D + .05, .55, "granit")
        x = c
    b.sweep([(W, 4.0), (0, 4.0)], [(-p, q) for p, q in p_cornice(.14, .09)], out, "stuck")
    b.sweep([(W, TOP - .30), (0, TOP - .30)], [(-p, q) for p, q in p_cornice(.28, .30)], out, "stuck")
    pr = [(.07 * math.cos(math.radians(a)), .07 * math.sin(math.radians(a))) for a in range(180, 361, 20)]
    pr += [(.063 * math.cos(math.radians(a)), .063 * math.sin(math.radians(a))) for a in range(360, 179, -20)]
    b.prism([(D + .37 + p[0], TOP + .05 + p[1]) for p in pr], [], 0, W, side(), "zink")
    X = .22
    b.tube([(X, D + .37, TOP), (X, D + .37, TOP - .12), (X, D + .12, TOP - .5), (X, D + .12, .25), (X, D + .17, .08), (X, D + .26, .04)], .05, "zink", 12)
    for z in (1.8, 3.6, 5.9, 8.2, 10.5, 12.8):
        b.lathe([(.051, z - .02), (.058, z - .02), (.058, z + .02), (.051, z + .02)], X, D + .12, "zink", 12)
    H.put(to_mesh(b, H.name + "_rueckseite", .003))


def yard():
    H = House("hof")
    b = MeshBuilder()
    wall(b, -.15, Y0, .15, Y1, 2.25)
    wall(b, 14.45, Y0, 14.75, Y1, 2.25)
    wall(b, .15, Y1, 14.45, Y1 + .3, 2.25)
    H.put(to_mesh(b, "hofmauern", .006))
    b = MeshBuilder()                                     # Mauern der Nachbargrundstücke
    for q in ((-27.6, Y1, -.15, Y1 + .3), (14.75, Y1, 41.4, Y1 + .3), (-13.1, Y0, -12.85, Y1), (26.7, Y0, 26.95, Y1),
              (-6.0, Y1 + .3, -5.75, 36.0), (8.6, Y1 + .3, 8.85, 36.0), (21.0, Y1 + .3, 21.25, 36.0)):
        wall(b, *q, 2.0, 4.5)
    H.put(to_mesh(b, "fern_mauern"))
    b = MeshBuilder()                                     # Zaun auf niedriger Mauer
    for a, c in ((.15, GATE[0] - .36), (GATE[1] + .36, 14.45)):
        b.box(a, YF - .12, -.3, c, YF + .12, .42, "hofmauer")
        b.box(a, YF - .16, .42, c, YF + .16, .49, "granit")
        n = round((c - a) / 2.2)
        for i in range(n):
            u, v = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
            b.add(railing(v - u - .02, .80), Matrix.Translation((u + .01, YF, .49)))
    for x in (GATE[0] - .18, GATE[1] + .18):
        b.box(x - .18, YF - .18, -.3, x + .18, YF + .18, 1.72, "hofmauer")
        b.box(x - .24, YF - .24, 1.72, x + .24, YF + .24, 1.80, "granit")
        b.lathe([(.06, 1.80), (.05, 1.84), (.10, 1.89), (.135, 1.97), (.12, 2.06), (.07, 2.12), (.0005, 2.14)], x, YF, "granit", 24)
    b.box(GATE[0], YF - .15, -.2, GATE[1], YF + .15, -.004, "granit")
    H.put(to_mesh(b, "zaun", .003))
    w = (GATE[1] - GATE[0]) / 2 - .012
    H.put(piece("gartentor_l", lambda: gate_leaf(w, 1.3), .001), GATE[0] + .006, YF, .03, move=("dreh", 95))
    H.put(piece("gartentor_r", lambda: mirror_x(gate_leaf(w, 1.3)), .001), GATE[1] - .006, YF, .03, move=("dreh", -95))
    pergola(H)
    shed(H)
    pump(H)
    swing(H)
    bins(H)
    beds(H)
    parasol(H, 10.4, 16.0)
    b = MeshBuilder()                                     # Lichtschalter neben der Hoftür
    b.box(-.045, -.012, -.045, .045, 0, .045, "porzellan")
    H.put(to_mesh(b, "schalterdose", .003), 8.62, Y0 + .0, 1.25, math.pi)
    b = MeshBuilder()
    b.lathe([(.022, 0), (.022, .012), (.010, .016)], 0, 0, "porzellan", 16)
    b.box(-.005, -.017, .012, .005, .017, .034, "messing")
    b.v = [(p[0], -p[2], p[1]) for p in b.v]
    H.put(to_mesh(b, "lichtschalter", .001), 8.62, Y0 + .012, 1.25, math.pi, move=("kipp", 40))
    return H
