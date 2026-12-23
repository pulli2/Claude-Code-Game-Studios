"""Möbel und Geräte aus dem Baukasten. Rückseite bei y = 0, Front zeigt nach -y, Ursprung am Boden.

Bewegliche Teile liefern die set_*-Funktionen als eigene Objekte (Namensregeln siehe README).
"""
import math

from mathutils import Matrix, Vector, noise

from kit import *  # noqa: F401,F403
import house as h


def cloth(b, fn, nu, nv, mat):
    """Weiche Fläche aus fn(u, v) mit u, v in 0..1."""
    base = len(b.v)
    b.v += [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    for j in range(nv):
        for i in range(nu):
            a = base + j * (nu + 1) + i
            b.sheets.add(len(b.f))
            b.f.append((a, a + 1, a + nu + 2, a + nu + 1))
            b.m.append(mat)
            b.s.append(True)


def pillow(b, x, y, z, w, d, t, mat, tilt=0.0, rot=0.0, seed=0):
    p = MeshBuilder()
    rings = []
    for k in range(9):
        a = -math.pi / 2 + math.pi * k / 8
        r = max(.02, math.cos(a) ** .55)
        ring = []
        for q in ellipse_ring(0, 0, w / 2 * r, d / 2 * r, t / 2 * math.sin(a), 4.5, 36):
            n = noise.noise(Vector((q[0] * 6 + seed, q[1] * 6, q[2] * 4))) * .014
            ring.append((q[0], q[1], q[2] * (1 - .35 * (abs(q[0]) / (w / 2)) ** 4) + n))
        rings.append(ring)
    loft(p, rings, mat)
    b.add(p, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(tilt, 4, "X"))


def duvet(b, w, y0, y1, top, mat, seed=0, drop=.24, turn=.0):
    """Bettdecke von y0 (Kopf) bis y1 (Fuß, kleiner), fällt an drei Seiten über die Matratze."""
    H, L = w / 2, y0 - y1

    def fn(u, v):
        s, t = (u * 2 - 1) * (H + drop), v * (L + drop)
        x, y, z = s, y0 - t, top + .055
        over = max(abs(s) - H, 0)
        foot = max(t - L, 0)
        if over:
            x = math.copysign(H + .035 + .03 * min(over / .08, 1), s)
            z -= over
        if foot:
            y = y1 - .035 - .03 * min(foot / .08, 1)
            z = min(z, top + .055 - foot)
        if not over and not foot:
            e = min((H - abs(s)) / .12, (L - t) / .12, 1)
            z -= .03 * (1 - e) ** 2
        n = noise.noise(Vector((s * 2.2 + seed, t * 1.6, seed))) * .035 + noise.noise(Vector((s * 6 + t * 3, t * 5 + seed, 3))) * .013
        f = noise.noise(Vector((s * 9 if foot else t * 9, seed, 1))) * .022
        if over:
            x += math.copysign(f, s)
        elif foot:
            y -= f
        else:
            z += n
        if t < .05:
            z -= .03 * (1 - t / .05)
        return x, y, z

    cloth(b, fn, 44, 48, mat)


def bed(w=1.6, l=2.0, wood="eiche", cover="stoff_leinen", pil="stoff_weiss", head=1.05, seed=1, pillows=2):
    b = MeshBuilder()
    x = w / 2 + .05
    b.box(-x, -.05, 0, x, 0, head, wood)
    b.box(-x + .06, -.062, head * .52, x - .06, -.05, head - .07, wood)
    for s in (-1, 1):
        b.box(s * x - .02, -l - .06, .16, s * x + .02, -.05, .36, wood)
        b.box(s * x - .035, -l - .10, 0, s * x + .035, -l - .03, .40, wood)
    b.box(-x, -l - .08, .16, x, -l - .05, .38, wood)
    b.box(-w / 2, -l - .04, .22, w / 2, -.06, .30, wood)
    m = [ellipse_ring(0, -l / 2 - .05, w / 2 * k, l / 2 * k, z, 14, 48) for k, z in ((.97, .30), (1, .33), (1, .50), (.97, .53))]
    loft(b, m, pil)
    duvet(b, w, -.62, -l - .04, .53, cover, seed)
    for i in range(pillows):
        px = (i - (pillows - 1) / 2) * w / max(pillows, 1)
        pillow(b, px, -.32, .62, min(.72, w * .8), .46, .17, pil, .30, (.05, -.06)[i % 2], seed + i * 3)
    return b


def bunk_bed(l=2.0, w=.92, wood="kiefer"):
    """Etagenbett, Länge entlang x, Rückseite an der Wand; Leiter rechts vorn. Schubkästen separat."""
    b = MeshBuilder()
    for x in (0, l + .08):
        for y in (-w - .06, -.06):
            b.box(x - .035, y - .0, 0, x + .035, y + .06, 1.72, wood)
        for z in (.32, .62, 1.22, 1.50, 1.68):
            b.box(x - .012, -w, z, x + .012, -.05, z + .09, wood)
    for z in (.30, 1.22):
        for y in (-w - .045, -.045):
            b.box(.03, y, z, l + .05, y + .025, z + .14, wood)
        b.box(.03, -w - .02, z + .05, l + .05, -.03, z + .07, wood)
        m = [ellipse_ring(l / 2 + .04, -w / 2 - .03, (l / 2 - .02) * k, (w / 2 - .03) * k, q, 14, 44) for k, q in ((.98, z + .07), (1, z + .09), (1, z + .20), (.98, z + .22))]
        loft(b, m, "stoff_weiss")
    b.box(.03, -w - .045, 1.62, l * .68, -w - .02, 1.70, wood)       # Absturzsicherung
    b.box(.03, -.045, 1.62, l + .05, -.02, 1.70, wood)
    b.box(l * .68 - .03, -w - .045, 1.36, l * .68 + .03, -w - .02, 1.70, wood)
    for x in (l * .76, l + .0):
        b.box(x - .02, -w - .09, 0, x + .02, -w - .05, 1.72, wood)
    for i in range(5):
        b.box(l * .76, -w - .085, .24 + i * .27, l, -w - .055, .27 + i * .27, wood)
    q = MeshBuilder()                                                # Decken liegen längs: Kopf links
    duvet(q, w - .08, 0, -1.35, 0, "stoff_sterne", 4, .10)
    R = Matrix.Rotation(math.pi / 2, 4, "Z")
    b.add(q, Matrix.Translation((.62, -w / 2 - .03, .52)) @ R)
    q = MeshBuilder()
    duvet(q, w - .08, 0, -1.35, 0, "stoff_rot", 9, .06)
    b.add(q, Matrix.Translation((.62, -w / 2 - .03, 1.44)) @ R)
    pillow(b, .32, -w / 2 - .03, .60, .40, .62, .14, "stoff_sterne", 0, 0, 2)
    pillow(b, .32, -w / 2 - .03, 1.52, .40, .62, .14, "stoff_weiss", 0, 0, 5)
    return b


def table(l=1.8, w=.9, z=.75, top="eiche", legs="eiche", steel=False):
    """Tisch, Ursprung Mitte am Boden, Länge entlang x."""
    b, X, Y = MeshBuilder(), l / 2, w / 2
    b.box(-X, -Y, z - (.045 if steel else .032), X, Y, z, top)
    if steel:
        for s in (-1, 1):
            a = s * (X - .16)
            for y in (-Y + .08, Y - .08):
                b.box(a - .025, y - .025, 0, a + .025, y + .025, z - .045, legs)
            for q in (0, z - .095):
                b.box(a - .025, -Y + .105, q, a + .025, Y - .105, q + .05, legs)
        return b
    b.box(-X + .07, -Y + .07, z - .13, X - .07, Y - .07, z - .032, legs)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (X - .09), sy * (Y - .09)
            b.box(cx - .035, cy - .035, z - .22, cx + .035, cy + .035, z - .032, legs)
            b.lathe([(.016, 0), (.022, .03), (.018, .07), (.03, .30), (.032, .40), (.022, .46), (.034, .49), (.034, z - .22)], cx, cy, legs, 16)
    return b


def shelf(w, hh, d, mat, n, legs=0.0):
    """Offenes Regal mit n Böden."""
    b, t = MeshBuilder(), .024
    for x in (0, w - t):
        b.box(x, -d, 0, x + t, 0, hh, mat)
    for i in range(n):
        z = legs + (hh - t - legs) * i / (n - 1)
        b.box(t, -d + .004, z, w - t, -.006, z + t, mat)
    b.box(t, -.008, legs, w - t, 0, hh, mat)
    return b


def set_fridge(H, x, y, z, rot, mat):
    """Runder Kühlschrank im Fünfzigerjahre-Stil mit beweglicher Tür und Fächern."""
    w, d, hh = .60, .62, 1.52

    def body():
        b = MeshBuilder()
        o = [(-w / 2, .09)] + [(-w / 2 + .09 - .09 * math.cos(a), hh - .09 + .09 * math.sin(a)) for a in [i * math.pi / 12 for i in range(7)]]
        o += [(-q[0], q[1]) for q in reversed(o)]
        i = [(q[0] * .86, .15 + (q[1] - .09) * .91) for q in o]
        b.prism(o, [i], 0.0, .50, front(), mat, mat, "porzellan")
        b.prism(i, [], .02, .035, front(), "porzellan")
        for s in (.42, .72, 1.02, 1.28):
            b.box(-.25, -.48, s, .25, -.04, s + .008, "glas")
        for s in (-1, 1):
            b.box(s * .22 - .03, -.44, 0, s * .22 + .03, -.06, .09, "schmiedeeisen")
        return b

    def door():
        b, r = MeshBuilder(), .09
        o = [(0, .11)] + [(r - r * math.cos(a), hh - r + r * math.sin(a)) for a in [i * math.pi / 12 for i in range(7)]]
        o += [(w - q[0], q[1]) for q in reversed(o)]
        k = [(w / 2 + (q[0] - w / 2) * .95, .82 + (q[1] - .82) * .975) for q in o]
        n = len(o)
        rings = [[(q[0], 0, q[1]) for q in o], [(q[0], -.045, q[1]) for q in o], [(q[0], -.075, q[1]) for q in k]]
        for a, c in zip(rings, rings[1:]):
            for j in range(n):
                b.face([a[j], a[(j + 1) % n], c[(j + 1) % n], c[j]], mat, True)
        b.face(rings[0][::-1], "porzellan")
        b.face(rings[-1], mat)
        b.tube([(.52, -.07, .95), (.52, -.115, .97), (.52, -.115, 1.17), (.52, -.07, 1.19)], .011, "edelstahl", 10)
        b.box(.06, .005, .45, .54, .07, .458, "porzellan")
        b.box(.06, .062, .45, .54, .07, .52, "porzellan")
        b.box(.06, .005, .85, .54, .07, .858, "porzellan")
        b.box(.06, .062, .85, .54, .07, .92, "porzellan")
        return b

    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("kuehlschrank_" + mat, body, .004), x, y, z, rot)
    p = (M @ Matrix.Translation((-w / 2, -.50, 0))).translation
    H.put(h.piece("kuehltuer_" + mat, door, 0), *p, rot, move=("dreh", -105))


def set_washer(H, x, y, z, rot):
    """Waschmaschine mit Trommel und Bullauge."""
    def body():
        b, w, d, hh = MeshBuilder(), .60, .56, .85
        c = [(.20 * math.cos(a), .43 + .20 * math.sin(a)) for a in [TAU * i / 32 for i in range(32)]]
        b.prism(rect(-w / 2, .02, w / 2, hh - .02), [c], 0, d, front(), "porzellan", "porzellan", "edelstahl")
        b.box(-w / 2 - .005, -d - .01, hh - .02, w / 2 + .005, .0, hh, "porzellan")
        b.box(-w / 2 + .02, -d - .006, .70, w / 2 - .02, -d, .81, "lack_grau")
        b.lathe([(.03, 0), (.03, .02), (.026, .03)], 0, 0, "edelstahl", 20) if False else None
        k = MeshBuilder()
        k.lathe([(.034, 0), (.034, .016), (.028, .024)], 0, 0, "edelstahl", 24)
        b.add(k, Matrix.Translation((.08, -d - .006, .755)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for i in range(4):
            b.box(.15 + i * .032, -d - .011, .745, .168 + i * .032, -d - .006, .765, "porzellan")
        b.box(-w / 2 + .04, -d - .010, .715, -.09, -d - .006, .80, "porzellan")
        k = MeshBuilder()                                             # Trommel
        k.lathe([(.198, 0), (.198, .36), (.0005, .362)], 0, 0, "edelstahl", 32)
        b.add(k, Matrix.Translation((0, -d + .03, .43)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
        pillow(b, .02, -.30, .33, .28, .22, .14, "stoff_rot", .2, .4, 3)
        pillow(b, -.04, -.38, .37, .24, .20, .12, "stoff_weiss", -.3, 1.4, 6)
        return b

    def door():
        b, k = MeshBuilder(), MeshBuilder()
        k.lathe([(.165, 0), (.225, 0), (.23, .02), (.215, .035), (.175, .04), (.165, .03)], 0, 0, "edelstahl", 36)
        k.f, k.m, k.s = k.f[:-2], k.m[:-2], k.s[:-2]                  # Ring offen, Fläche innen schließen
        n = 36
        for j in range(n):
            a, c = TAU * j / n, TAU * (j + 1) / n
            k.face([(.165 * math.cos(a), .165 * math.sin(a), .03), (.165 * math.cos(c), .165 * math.sin(c), .03), (.165 * math.cos(c), .165 * math.sin(c), 0), (.165 * math.cos(a), .165 * math.sin(a), 0)], "edelstahl", True)
        g = MeshBuilder()
        g.lathe([(.166, .018), (.15, .005), (.10, -.03), (.0005, -.045), (.0005, -.040), (.10, -.024), (.15, .012), (.166, .024)], 0, 0, "glas", 36)
        k.add(g)
        b.add(k, Matrix.Translation((.23, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        b.box(.425, -.05, -.05, .455, -.03, .05, "lack_grau")
        return b

    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("waschmaschine", body, .002), x, y, z, rot)
    p = (M @ Matrix.Translation((-.23, -.565, .43))).translation
    H.put(h.piece("bullauge", door, .001), *p, rot, move=("dreh", -120))


def set_shower(H, x, y, z, tiles):
    """Eckdusche 95×95 cm in der Nordwestecke (x, y = Ecke), Glas mit Tür nach Süden."""
    s = .95

    def tray():
        b = MeshBuilder()
        b.box(0, -s, 0, s, 0, .035, "porzellan")
        for q in (rect(0, -s, s, 0),):
            b.sweep(q, [(0, .03), (.05, .03), (.05, .06), (0, .06)], plan(), "porzellan", closed=True)
        b.lathe([(.045, .035), (.045, .040), (.0005, .041)], s / 2, -s / 2, "edelstahl", 20)
        b.box(s - .02, -s + .02, .06, s - .012, -.004, 2.02, "glas")
        b.box(s - .026, -s, .06, s - .006, -s + .02, 2.03, "messing")
        b.box(s - .026, -s, 2.02, s - .006, 0, 2.036, "messing")
        b.box(0, -s - .006, 2.02, s, -s + .014, 2.036, "messing")
        b.box(0, -s - .002, .06, .24, -s + .006, 2.02, "glas")
        b.tube([(.04, -.45, .95), (.04, -.45, 2.12), (.10, -.45, 2.2), (.36, -.45, 2.2), (.38, -.45, 2.17)], .011, "messing", 10)
        b.lathe([(.012, 2.17), (.02, 2.15), (.12, 2.13), (.12, 2.118), (.0005, 2.117)], .38, -.45, "messing", 32)
        for d in (-.12, .12):
            b.tube([(.0, -.45 + d, 1.02), (.05, -.45 + d, 1.02)], .02, "messing", 12)
            b.lathe([(.03, 1.0), (.03, 1.04), (.02, 1.045)], .06, -.45 + d, "messing", 12)
        b.tube([(.045, -.6, 1.02), (.045, -.3, 1.02)], .014, "messing", 10)
        b.box(.0, -.09, 1.1, .22, .0, 1.11, "marmor")
        return b

    def door():
        b = MeshBuilder()
        b.box(0, -.002, .07, .67, .006, 2.01, "glas")
        for q in (.35, 1.7):
            b.box(-.02, -.012, q, .05, .016, q + .07, "messing")
        b.tube([(.60, 0, .95), (.60, -.045, .95), (.60, -.045, 1.2), (.60, 0, 1.2)], .008, "messing", 8)
        return b

    H.put(h.piece("dusche", tray, .002), x, y, z)
    H.put(h.piece("duschtuer", door, 0), x + .255, y - s, z, move=("dreh", -85))


def easel():
    """Staffelei; Bildträger bei z = 0,85, nach hinten geneigt."""
    b, m = MeshBuilder(), "eiche"
    t = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.radians(-10), 4, "X")
    q = MeshBuilder()
    for s in (-1, 1):
        q.tube([(s * .33, 0, 0), (s * .05, 0, 1.95)], .017, m, 8)
    q.box(-.022, -.012, .35, .022, .02, 2.05, m)
    q.box(-.27, -.012, .40, .27, .016, .44, m)
    q.box(-.36, -.07, .80, .36, .015, .835, m)
    q.box(-.36, -.075, .835, .36, -.065, .85, m)
    q.box(-.05, -.05, 1.62, .05, .02, 1.66, m)
    b.add(q, t)
    b.tube([(0, .33, 1.85), (0, .80, 0)], .017, m, 8)
    return b


def plan_chest_body(w=1.25, d=.82):
    b = MeshBuilder()
    m = "eiche"
    b.box(0, -d, .10, .03, 0, .88, m)
    b.box(w - .03, -d, .10, w, 0, .88, m)
    b.box(.03, -.02, .10, w - .03, 0, .88, m)
    b.box(-.02, -d - .03, .88, w + .02, 0, .915, m)
    b.box(.03, -d, .10, w - .03, -.02, .13, m)
    for x in (.05, w - .11):
        for y in (-d + .04, -.1):
            b.box(x, y, 0, x + .06, y + .06, .10, m)
    return b


def set_plan_chest(H, x, y, z, rot):
    """Grafikschrank mit sechs flachen Schubladen voller Papier."""
    w, d, n = 1.25, .82, 6
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("grafikschrank", plan_chest_body, .003), x, y, z, rot)

    def dr():
        b, W, hh = MeshBuilder(), w - .066, .122
        b.box(0, -.02, .002, W, 0, hh - .003, "eiche")
        for q in (.25, .75):
            b.tube([(W * q - .05, -.018, .06), (W * q - .05, -.04, .055), (W * q + .05, -.04, .055), (W * q + .05, -.018, .06)], .005, "messing", 8)
        b.box(W / 2 - .05, -.024, .045, W / 2 + .05, -.02, .085, "messing")
        b.box(.004, 0, .008, W - .004, d - .05, .018, "eiche")
        b.box(.004, 0, .018, .014, d - .05, .09, "eiche")
        b.box(W - .014, 0, .018, W - .004, d - .05, .09, "eiche")
        b.box(.014, d - .06, .018, W - .014, d - .05, .09, "eiche")
        b.box(.06, .06, .018, W - .08, d - .10, .045, "papier")
        return b

    for i in range(n):
        p = (M @ Matrix.Translation((.033, -d + .004, .131 + i * .1245))).translation
        H.put(h.piece("planlade", dr, .0015), *p, rot, move=("zug", 45))


def set_piano(H, x, y, z, rot, m="lack_schwarz"):
    """Klavier (1,48 m breit) mit Klappe und Notenpult."""
    W = 1.48

    def body():
        b, X = MeshBuilder(), W / 2
        for s in (-1, 1):
            b.prism([(0, 0), (.60, 0), (.60, .10), (.40, .14), (.40, .56), (.60, .60), (.60, .76), (.34, .80), (.34, 1.22), (0, 1.22)], [],
                    s * X - (.045 if s > 0 else 0), s * X + (.045 if s < 0 else 0), lambda u, v, d: (d, -u, v), m)
        b.box(-X - .02, -.38, 1.22, X + .02, .0, 1.25, m)
        b.box(-X + .045, -.33, .80, X - .045, -.31, 1.22, m)
        b.box(-X + .045, -.38, .06, X - .045, -.35, .58, m)
        b.box(-X + .045, -.02, .0, X - .045, .0, 1.22, "eiche_dunkel")
        b.box(-X + .045, -.60, .60, X - .045, -.02, .66, m)
        b.sweep(rect(-X + .16, .16, X - .16, .50), [(0, -.01), (0, .008), (.012, .014), (.024, .002), (.024, -.01)], front(-.38), m, closed=True)
        n, x0 = 52, -.614
        p = 1.228 / n
        for i in range(n):
            b.box(x0 + i * p + .0006, -.565, .66, x0 + (i + 1) * p - .0006, -.42, .688, "porzellan")
            if (i + 5) % 7 in (0, 1, 3, 4, 5) and i < n - 1:
                b.box(x0 + (i + 1) * p - .006, -.515, .688, x0 + (i + 1) * p + .006, -.42, .70, "lack_schwarz")
        for s in (-1, 1):
            b.box(s * .665 - .05, -.59, .66, s * .665 + .05, -.42, .70, m)
        b.box(-X + .045, -.42, .66, X - .045, -.31, .80, m)
        for i in (-1, 0, 1):
            b.tube([(i * .07, -.36, .10), (i * .07, -.50, .055)], .012, "messing", 8)
            b.box(i * .07 - .02, -.55, .045, i * .07 + .02, -.48, .055, "messing")
        b.box(-.32, -.36, .92, .32, -.335, .935, m)
        b.box(-.30, -.345, .935, -.02, -.337, 1.20, "papier")
        b.box(.0, -.345, .935, .28, -.337, 1.20, "papier")
        return b

    def lid():
        b = MeshBuilder()
        b.box(-.69, -.185, -.008, .69, 0, .010, m)
        b.box(-.69, -.195, -.05, .69, -.178, .010, m)
        return b

    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("klavier", body, .003), x, y, z, rot)
    H.put(h.piece("klavierklappe", lid, .003), *(M @ Matrix.Translation((0, -.405, .765))).translation, rot, move=("kipp", -100))


def enlarger():
    """Vergrößerungsgerät für die Dunkelkammer."""
    b = MeshBuilder()
    b.box(-.22, -.46, 0, .22, 0, .025, "eiche")
    b.box(-.15, -.40, .025, .15, -.14, .032, "papier")
    b.tube([(0, -.05, .02), (0, -.09, .95)], .02, "edelstahl", 14)
    b.box(-.05, -.16, .60, .05, -.04, .70, "lack_schwarz")
    b.lathe([(.03, .44), (.035, .45), (.035, .50), (.06, .56), (.085, .62), (.085, .66), (.09, .67), (.10, .80), (.09, .90), (.05, .95), (.015, .965)], 0, -.27, "lack_schwarz", 28)
    b.box(-.10, -.37, .655, .10, -.17, .668, "edelstahl")
    b.tube([(.05, -.10, .65), (.09, -.10, .65)], .02, "edelstahl", 12)
    return b


def tray(w, d, mat):
    b = MeshBuilder()
    b.box(0, 0, 0, w, d, .006, mat)
    b.sweep(rect(0, 0, w, d), [(0, .0), (.008, .0), (.0, .055), (-.012, .055)], plan(), mat, closed=True)
    b.box(.012, .012, .02, w - .012, d - .012, .024, "wasser_still")
    return b


def canvas(w, hh):
    """Keilrahmen; das Bild setzt Godot davor."""
    b = MeshBuilder()
    b.box(-w / 2, 0, 0, w / 2, .022, hh, "leinwand")
    return b


def toy_chest(w=.9, d=.45, hh=.42):
    b, m, t = MeshBuilder(), "lack_blau", .02
    b.box(0, -d, .03, t, 0, hh, m)
    b.box(w - t, -d, .03, w, 0, hh, m)
    b.box(t, -d, .03, w - t, -d + t, hh, m)
    b.box(t, -t, .03, w - t, 0, hh, m)
    b.box(t, -d + t, .05, w - t, -t, .07, "kiefer")
    for i in range(5):
        a = .06 + i * (w - .12) / 5
        b.box(a, -d - .008, .10, a + (w - .12) / 5 - .02, -d, hh - .07, "kiefer")
    return b


def set_toy_chest(H, x, y, z, rot):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("spielkiste", toy_chest, .003), x, y, z, rot)

    def lid():
        b = MeshBuilder()
        b.box(-.46, -.47, 0, .46, 0, .022, "kiefer")
        return b
    H.put(h.piece("spielkistendeckel", lid, .004), *(M @ Matrix.Translation((.45, 0, .422))).translation, rot, move=("kipp", -95))


def rope_swing(l):
    """Zimmerschaukel, Ursprung am Deckenhaken."""
    b = MeshBuilder()
    for s in (-1, 1):
        b.tube([(s * .19, 0, 0), (s * .21, 0, -l)], .008, "seil", 8)
        b.lathe([(.018, -l - .045), (.018, -l - .02), (.006, -l - .012)], s * .21, 0, "seil", 10)
    b.box(-.25, -.09, -l - .02, .25, .09, -l + .005, "lack_rot")
    return b


def play_shelf():
    """Kallax-ähnliches Würfelregal, 4×2 Fächer, liegend; drei Fächer mit Kästen (separat)."""
    b, w, hh, d, t = MeshBuilder(), 1.49, .77, .39, .03
    b.box(0, -d, 0, w, 0, t, "lack_weiss")
    b.box(0, -d, hh - t, w, 0, hh, "lack_weiss")
    b.box(t, -.01, t, w - t, 0, hh - t, "lack_weiss")
    b.box(t, -d + .002, hh / 2 - .01, w - t, -.01, hh / 2 + .01, "lack_weiss")
    for i in range(5):
        x = i * (w - t) / 4
        for z0, z1 in ((t, hh / 2 - .01), (hh / 2 + .01, hh - t)):
            b.box(x, -d, z0, x + t, 0, z1, "lack_weiss") if i in (0, 4) else b.box(x + .005, -d + .002, z0, x + t - .005, -.01, z1, "lack_weiss")
    return b


def set_play_shelf(H, x, y, z, rot):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.put(h.piece("wuerfelregal", play_shelf, .002), x, y, z, rot)
    for i, c in ((0, "stoff_rot"), (2, "vorhang_d"), (3, "stoff_rot")):
        def bx():
            b, W, HH, D = MeshBuilder(), .315, .30, .35
            b.box(0, 0, 0, W, .012, HH, c)
            b.box(0, .012, 0, .012, D, HH, c)
            b.box(W - .012, .012, 0, W, D, HH, c)
            b.box(.012, D - .012, 0, W - .012, D, HH, c)
            b.box(.012, .012, 0, W - .012, D - .012, .01, c)
            b.box(W / 2 - .04, -.004, HH - .07, W / 2 + .04, 0, HH - .045, "messing")
            return b
        p = (M @ Matrix.Translation((.038 + i * .365, -.385, .034))).translation
        H.put(h.piece("stoffkasten_" + c, bx, .004), *p, rot, move=("zug", 28))
