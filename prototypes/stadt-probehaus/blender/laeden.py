"""Ladeneinbauten und Wohnungen der Altbaustraße.

Feste Einbauten entstehen hier als Netze, bewegliche Teile über Objektnamen, alle übrigen Gegenstände landen als
Liste H.props (Modellname, Lage, Drehung, Optionen) in strasse.json und werden in Godot aufgestellt.
"""
import math
import random

from mathutils import Matrix

import house as h
import moebel as mo
from kit import *  # noqa: F401,F403

piece = h.piece
HALF = math.pi / 2


class Ort:
    """Bezugsrahmen an einer Wand: x nach rechts entlang der Wand, y in die Wand, Front zeigt nach -y."""

    def __init__(self, H, x, y, z=0.0, rot=0.0):
        self.H, self.M, self.rot = H, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z"), rot

    def at(self, x=0, y=0, z=0):
        return tuple((self.M @ Matrix.Translation((x, y, z))).translation)

    def fix(self, me, x=0, y=0, z=0, rot=0.0, solid=True):
        (self.H.w if solid else self.H.z)(me, *self.at(x, y, z), self.rot + rot)

    def move(self, me, x, y, z, how, rot=0.0):
        self.H.put(me, *self.at(x, y, z), self.rot + rot, move=how)

    def p(self, name, x=0, y=0, z=0, deg=0.0, **o):
        self.H.props.append([name, *[round(v, 4) for v in self.at(x, y, z)], round(math.degrees(self.rot) + deg, 1), o])


def walls(H, r, z=0.0):
    """Rahmen an den vier Wänden des Rechtecks r = [x0, y0, x1, y1]; Ursprung links, wenn man vor der Wand steht."""
    x0, y0, x1, y1 = r
    return dict(N=Ort(H, x0, y1, z, 0), S=Ort(H, x1, y0, z, math.pi), W=Ort(H, x0, y0, z, HALF), O=Ort(H, x1, y1, z, -HALF))


# ---- Bauteile ------------------------------------------------------------------------------------------
def desk(w, d, hh, mat, top="eiche", foot=True):
    """Ladentheke: Front mit Füllungen, Rückseite offen mit Fachboden."""
    b = MeshBuilder()
    b.box(.03, -d + .06, 0, w - .03, -.05, .09, "schmiedeeisen")
    b.box(0, -d, .09, w, -d + .03, hh, mat)
    for x in (0, w - .03):
        b.box(x, -d + .03, .09, x + .03, 0, hh, mat)
    b.box(.03, -d + .03, .45, w - .03, -.02, .475, "eiche")
    b.box(.03, -d + .03, .09, w - .03, -.02, .115, "eiche")
    n = max(1, round(w / .7))
    p = w / n
    for i in range(n):
        b.sweep(rect(i * p + .06, .18, (i + 1) * p - .06, hh - .10), [(0, -.01), (0, .016), (.02, .022), (.04, .004), (.04, -.01)], front(-d), mat, closed=True)
    b.box(-.04, -d - .05, hh, w + .04, .03, hh + .04, top)
    if foot:
        b.tube([(.1, -d - .09, .20), (w - .1, -d - .09, .20)], .018, "messing", 10)
        for i in range(max(2, round(w / 1.2) + 1)):
            x = .15 + i * (w - .3) / max(1, round(w / 1.2))
            b.tube([(x, -d + .01, .20), (x, -d - .09, .20)], .010, "messing", 6)
    return b


def vitrine(w, d, hh):
    b = MeshBuilder()
    for z in (.01, hh * .5):
        b.box(.01, -d + .02, z, w - .01, -.02, z + .010, "glas" if z > .1 else "marmor")
    for x in (.0, w - .008):
        b.box(x, -d, 0, x + .008, 0, hh, "glas")
    b.box(0, -d, 0, w, -d + .008, hh, "glas")
    b.box(-.01, -d - .012, hh, w + .01, .0, hh + .022, "messing")
    for x in (0, w):
        for y in (-d, -.012):
            b.box(x - .010, y - .004, 0, x + .010, y + .016, hh, "messing")
    return b


def wall_shelf(w, hh, d, mat, n, base=.0, crownp=True, back=None):
    """Hohes Wandregal mit n Böden, Kranz und Sockel. Bodenoberkanten: siehe levels()."""
    b, tt = MeshBuilder(), .028
    m = max(1, round(w / 1.05))
    for i in range(m + 1):
        x = i * (w - tt) / m
        b.box(x, -d, 0, x + tt, 0, hh, mat)
    for z in levels(hh, n, base):
        b.box(tt, -d + .006, z - .024, w - tt, -.012, z, mat)
    b.box(tt, -.012, base, w - tt, 0, hh, back or mat)
    if base:
        b.box(.0, -d - .0, 0, w, -d + .02, base - .024, mat)
    if crownp:
        b.box(-.01, -d - .01, hh, w + .01, 0, hh + .03, mat)
        b.sweep([(w + .01, 0), (w + .01, -d - .01), (-.01, -d - .01), (-.01, 0)], [(0, hh + .03), (-.02, hh + .03), (-.06, hh + .10), (-.06, hh + .12), (0, hh + .12)], plan(), mat)
        b.box(-.01, -d - .01, hh + .10, w + .01, 0, hh + .12, mat)
    return b


def levels(hh, n, base=0.0):
    z0 = base if base else .06
    return [z0 + i * (hh - z0) / n for i in range(n)]


def loaf(l, w, hh, seed=0, cuts=3):
    b = MeshBuilder()
    rings = []
    for i in range(13):
        a = math.pi * i / 12
        r = max(.03, math.sin(a) ** .55)
        x = -l / 2 * math.cos(a)
        ring = []
        for k in range(16):
            q = TAU * k / 16
            yy, zz = math.cos(q) * w / 2 * r, math.sin(q) * hh / 2 * r
            ring.append((x, yy, max(zz, -hh * .30) + hh * .30 + (.010 if abs(math.sin(i * math.pi / 12 * cuts * 2)) < .3 and zz > hh * .25 else 0)))
        rings.append(ring)
    loft(b, rings, "brot")
    return b


def crate_slope(w=.62, d=.42):
    """Schräge Obstkiste."""
    b = MeshBuilder()
    for x in (0, w - .014):
        b.box(x, -d, 0, x + .014, 0, .16, "kiefer")
    for y in (-d, -.012):
        for z in (.0, .09):
            b.box(0, y, z, w, y + .012, z + .07, "kiefer")
    for i in range(5):
        b.box(.014, -d + .012 + i * (d - .024) / 5 + .004, .0, w - .014, -d + .012 + (i + 1) * (d - .024) / 5 - .004, .010, "kiefer")
    return b


def mirror_glass(w, hh, frame="messing"):
    b = MeshBuilder()
    b.box(-w / 2, -.018, 0, w / 2, -.004, hh, "spiegel")
    b.sweep(rect(-w / 2, 0, w / 2, hh), [(.012, -.0), (.012, .034), (-.04, .040), (-.05, .01), (-.05, .0)], front(), frame, closed=True)
    return b


def cinema_seat():
    """Fester Teil: Lehne, Armstützen, Fuß. Front -y, Breite .58."""
    b = MeshBuilder()
    for s in (-1, 1):
        b.box(s * .27 - .03, -.52, 0, s * .27 + .03, -.02, .56, "lack_schwarz")
        b.box(s * .27 - .035, -.54, .56, s * .27 + .035, -.06, .60, "eiche_dunkel")
    rings = [[(x * w, y, z) for x, y in ((-.24, -.10), (-.18, -.145), (.18, -.145), (.24, -.10), (.24, -.03), (-.24, -.03))]
             for z, w in ((.38, 1), (.42, 1), (.80, 1), (.95, .97), (1.0, .85))]
    rings = [[(x, y + (z - .4) * .16, z) for x, y, z in r] for r in rings]
    loft(b, rings, "samt_rot")
    return b


def cinema_flap():
    b = MeshBuilder()
    rings = [ellipse_ring(0, -.21, .235 * k, .215 * k, z, 7, 28) for k, z in ((.93, -.09), (1, -.07), (1, -.01), (.96, .012), (.8, .022))]
    loft(b, rings, "samt_rot")
    return b


def workbench(w=2.0, d=.75):
    b = MeshBuilder()
    b.box(0, -d, .80, w, 0, .87, "kantholz")
    for x in (.08, w - .18):
        for y in (-d + .05, -.15):
            b.box(x, y, 0, x + .10, y + .10, .80, "kantholz")
    b.box(.1, -d + .1, .20, w - .1, -.1, .23, "bretter")
    b.box(.10, -d + .06, .70, w - .10, -d + .10, .80, "kantholz")
    b.box(.10, -.10, .70, w - .10, -.06, .80, "kantholz")
    return b


def planks(seed=0):
    b, r = MeshBuilder(), random.Random(seed)
    for i in range(9):
        y, w, z = -.10 - (i % 3) * .05, r.uniform(.10, .20), r.uniform(1.9, 2.7)
        x = .02 + i * .16
        tilt = .10 + (i % 3) * .02
        b.prism([(y - z * tilt, 0), (y - z * tilt + .03, 0), (-.0 - (i % 3) * .035, z), (-.03 - (i % 3) * .035, z)], [], x, x + w * .8, side(), ("kiefer", "eiche", "kantholz")[i % 3])
    return b


def key_rack(n=7, m=4):
    b = MeshBuilder()
    w, hh = n * .17 + .06, m * .20 + .06
    b.box(0, -.10, 0, w, 0, hh, "eiche_dunkel")
    for i in range(n):
        for j in range(m):
            x, z = .045 + i * .17, .05 + j * .20
            b.box(x, -.106, z, x + .14, -.10, z + .16, "wand_dunkel")
            b.lathe([(.006, z + .10), (.006, z + .11)], x + .07, -.115, "messing", 6)
            if (i * 3 + j) % 4:
                b.box(x + .06, -.125, z + .03, x + .08, -.12, z + .10, "messing")
                b.box(x + .045, -.128, z + .008, x + .095, -.118, z + .045, "lack_wein")
    return b


def poster(H, n, x, y, z, w, hh, deg):
    H.props.append(["bild:" + n, round(x, 4), round(y, 4), round(z, 4), round(deg, 1), dict(w=w, h=hh)])


def shelf_props(o, w, hh, n, d, stock, r, base=0.0, step=.22, x0=.08, skip=.12):
    """Füllt Regalböden: stock = [(Name, Optionen, Platzbedarf)]."""
    for z in levels(hh, n, base):
        x = x0
        while x < w - .12:
            name, opt, need = r.choice(stock)
            if x + need > w - .06:
                break
            if r.random() > skip:
                o.p(name, x + need / 2, -d * .52, z + .002, r.uniform(-8, 8) if not opt.get("dreh") else r.uniform(0, 360), **{k: v for k, v in opt.items() if k != "dreh"}, solid=False)
            x += need


B = lambda only, **k: ("wine_bottles_01", dict(only=[only], dreh=1, **k), .125)
BOOKS = ("book_encyclopedia_set_01", {}, .285)


# ---- Läden ------------------------------------------------------------------------------------------------
def bakery(H, r, W, c):
    m, (x0, y0, x1, y1) = H.S["farbe"], r
    L = x1 - x0 - 1.35
    o = Ort(H, x0 + .05, 5.75)
    o.fix(piece(f"theke_{L:.2f}_{m}", lambda: desk(L, .62, .92, m, "marmor"), .002))
    o.fix(piece(f"vitrine_{L * .7:.2f}", lambda: vitrine(L * .7, .50, .46), 0), .1, -.03, .96)
    n = int(L * .7 / .17)
    for i in range(n):
        o.p("croissant", .24 + i * .16, -.18 - (i % 2) * .16, .985, 70 + i * 23, solid=False)
        if i % 3 == 0:
            o.p(("carrot_cake", "strawberry_chocolate_cake")[i % 2], .32 + i * .16, -.28, 1.205, i * 40, solid=False)
    o.p("CashRegister_01", L * .7 + .42, -.30, .96, 180)
    q = W["N"]
    w = x1 - x0 - 1.6
    q.fix(piece(f"brotregal_{w:.2f}", lambda: wall_shelf(w, 2.35, .42, "eiche", 5, .55), .002), .08)
    for j, z in enumerate(levels(2.35, 5, .55)):
        k = 0
        x = .22
        while x < w - .1:
            if j in (3, 4):
                q.fix(piece("baguette", lambda: loaf(.62, .075, .065, 1, 5), 0), x + .0, -.24, z, HALF, False)
                x += .095
            elif j % 2:
                q.fix(piece("rundbrot", lambda: loaf(.27, .25, .15, 2, 2), 0), x + .05, -.22, z, .3 * k, False)
                x += .30
            else:
                q.fix(piece("kastenbrot", lambda: loaf(.32, .15, .14, 3, 3), 0), x, -.22, z, HALF + .08 * (k % 3), False)
                x += .19
            k += 1
    at = 3.3                                                   # Bord mit Broten und Gläsern, darunter Körbe
    bo = Ort(H, *W["O"].at(at, 0, 1.42), W["O"].rot)
    bo.fix(piece("brotbord", lambda: wall_shelf(2.4, .84, .26, "eiche", 2, 0), .002))
    zs = list(levels(.84, 2, 0))
    for i in range(6):
        bo.fix(piece("kastenbrot", lambda: loaf(.32, .15, .14, 3, 3), 0), .30 + i * .20, -.14, zs[0], HALF + .06 * (i % 3), False)
    shelf_props(bo, 2.4, .84, 2, .26, [("ceramic_vase_02", dict(scale=.8), .2), ("long_life_food", {}, .20), ("wooden_bowl_01", {}, .28)], random.Random(5), x0=1.55)
    for i, n_ in enumerate(("wicker_basket_01", "wicker_basket_02", "wooden_crate_01")):
        W["O"].p(n_, at + .35 + i * .8, -.36, 0, i * 9)
    W["O"].p("hanging_picture_frame_03", at + 3.2, 0, 1.85, mode="wall")
    for i, x in enumerate((x0 + .8,)):
        H.props.append(["round_wooden_table_02", x, 2.2, 0, 0, {}])
        for s in (-1, 1):
            H.props.append(["painted_wooden_chair_01", x + .1, 2.2 + s * .68, 0, 0 if s > 0 else 180, dict(mass=4.0)])
        H.props.append(["tea_set_01", x, 2.15, .752, 0, dict(only=["cup_small_01"], mass=.25)])
    W["W"].p("hanging_picture_frame_01", 2.5, 0, 1.8, mode="wall")
    W["W"].p("wooden_cutting_board", 4.2, -.0, 1.5, mode="wall")
    window_goods(H, [("croissant", .15), ("wicker_basket_01", .4), ("strawberry_chocolate_cake", .35), ("carrot_cake", .35)])
    lamps(H, r, "hanging_industrial_lamp", 1.3)


def window_goods(H, goods):
    """Auslage auf den Brettern der Holz-Schaufenster."""
    r = random.Random(H.name)
    for q in H.S["eg"]:
        if q["a"] != "fenster":
            continue
        x, end, i = q["x"] - q["w"] / 2 + .32, q["x"] + q["w"] / 2 - .25, 0
        while x < end:
            g = goods[i % len(goods)]
            H.props.append([g[0], round(x + g[1] / 2, 3), .40, .65, r.uniform(-25, 25), dict(g[2] if len(g) > 2 else {}, solid=False)])
            x, i = x + g[1] + .04, i + 1


def lamps(H, r, model, e, ys=(2.4, 5.4), down=1.4):
    x0, _, x1, _ = r
    n = max(1, round((x1 - x0) / 4))
    zc = H.S["F"][1] - .30
    for y in ys:
        for i in range(n):
            H.lamps.append([model, round(x0 + (i + .5) * (x1 - x0) / n, 3), y, round(zc, 3), e, 6.5, down])


def bookshop(H, r, W, c):
    rnd = random.Random(3)
    x0, y0, x1, y1 = r
    m = "eiche_dunkel"
    for side_, a, L in (("W", 1.0, 5.9), ("O", .25, 5.6)):
        W[side_].fix(piece(f"buchregal_{L}", lambda: wall_shelf(L, 2.8, .30, m, 8, .12), .002), a)
        o = Ort(H, *W[side_].at(a, 0, 0), W[side_].rot)
        shelf_props(o, L, 2.8, 8, .30, [BOOKS] * 9 + [("ceramic_vase_02", dict(scale=.7), .2)], rnd, .12, skip=.04)
    q = W["N"]
    a = .1 if H.P["right"] else 1.35
    L = x1 - x0 - 1.5
    q.fix(piece(f"buchregal_{L:.2f}", lambda: wall_shelf(L, 2.8, .30, m, 8, .12), .002), a)
    shelf_props(Ort(H, *q.at(a), 0), L, 2.8, 8, .30, [BOOKS], rnd, .12, skip=.05)
    cx = (x0 + x1) / 2
    H.w(piece("buchtisch", lambda: mo.table(1.9, .9, .78, m, m), .003), cx, 3.6, 0)
    for i in range(6):
        H.props.append(["book_encyclopedia_set_01", cx - .65 + (i % 3) * .62, 3.38 + (i // 3) * .42, .782, (0, 90, 180)[i % 3], dict(solid=False)])
    H.props += [["ArmChair_01", cx - .4, 1.7, 0, 200, {}], ["side_table_01", cx + .45, 1.5, 0, 0, {}], ["vintage_oil_lamp", cx + .45, 1.5, .55, 0, {}],
                ["wooden_ladder", x0 + .62, 4.3, 0, 90, dict(solid=False)], ["horse_statue_01", cx, 3.6, .782, 30, dict(mass=.8)]]
    o = Ort(H, cx - .7, 6.4)
    o.fix(piece("theke_buch", lambda: desk(1.6, .6, .95, m), .002))
    o.p("CashRegister_01", .45, -.3, .99, 180)
    o.p("desk_lamp_arm_01", 1.3, -.25, .99, 160, scale=.6)
    window_goods(H, [("book_encyclopedia_set_01", .28), ("dutch_ship_medium", .55, dict(scale=.022)), ("book_encyclopedia_set_01", .28), ("mantel_clock_01", .36)])
    lamps(H, r, "modern_ceiling_lamp_01", 1.4, down=.8)
    H.rugs.append([cx - 1.3, 1.1, cx + 1.3, 2.7, "teppich"])


def wine(H, r, W, c):
    rnd = random.Random(5)
    x0, y0, x1, y1 = r
    m = "eiche_dunkel"
    st = [B("bordeaux"), B("burgundy"), B("alsace"), B("champagne"), B("bordeaux")]
    for s, a, L in (("W", 1.2, 4.6), ("O", .2, 5.2)):
        W[s].fix(piece(f"weinregal_{L}", lambda: wall_shelf(L, 2.5, .32, m, 6, .5), .002), a)
        shelf_props(Ort(H, *W[s].at(a), W[s].rot), L, 2.5, 6, .32, st, rnd, .5, skip=.10)
    q = Ort(H, x0 + 1.4, 6.3)
    L = x1 - x0 - 3.0
    q.fix(piece(f"weintheke_{L:.2f}", lambda: desk(L, .65, 1.02, "lack_wein", "eiche"), .002))
    q.p("CashRegister_01", .5, -.3, 1.06, 180)
    for i in range(3):
        q.p("wine_bottles_01", L - .3 - i * .2, -.3, 1.06, i * 70, only=[("bordeaux", "champagne", "alsace")[i]], mass=1.2)
    q.p("brass_goblets", L * .5, -.3, 1.06, 0, solid=False)
    for x, y in ((x0 + 2.4, 3.2), (x1 - 2.0, 4.1)):
        H.props += [["wine_barrel_01", x, y, 0, x * 30, {}], ["wine_bottles_01", x, y, .93, 0, dict(only=["burgundy"], mass=1.2)], ["CheeseBox_01", x + .15, y - .16, .93, 20, dict(mass=.4, scale=.8)]]
        for s in (-1, 1):
            H.props.append(["bar_chair_round_01", x + s * .72, y - .1, 0, 40, dict(mass=5.0)])
    for i in range(4):
        H.props.append(["wooden_crate_01", x1 - .75 - (i % 2) * .6, 1.3, .352 * (i // 2), 90 + i * 2, dict(mass=5.0)])
    q = W["N"]
    for i in range(3):
        q.p("wine_barrel_01", (.6 if H.P["right"] else 2.2) + i * .82, -.5, 0, i * 50)
    q.p("fancy_picture_frame_01", (x1 - x0) / 2, 0, 1.95, mode="wall")
    lamps(H, r, "hanging_industrial_lamp", 1.4)


def flowers(H, r, W, c):
    rnd = random.Random(7)
    x0, y0, x1, y1 = r
    def tiers():
        b = MeshBuilder()
        for i in range(3):
            y, z = -.32 - i * .30, .82 - i * .30
            b.box(0, y - .02, z - .03, 3.4, y + .28, z, "kiefer")
            for x in (.05, 1.68, 3.31):
                b.box(x, y, 0, x + .04, y + .04, z - .03, "kiefer")
        return b
    for s, a in (("W", 1.2), ("O", 1.0)):
        W[s].fix(piece("blumentreppe", tiers, .003), a)
        bo = Ort(H, *W[s].at(a + .3, 0, 1.55), W[s].rot)       # Wandbord mit Grünpflanzen über der Treppe
        bo.fix(piece("blumenbord", lambda: wall_shelf(2.8, .62, .24, "lack_salbei", 1, 0, False), .002))
        for j in range(7):
            bo.p(("blume:fern_02", "blume:calathea_orbifolia_01", "blume:anthurium_botany_01", "ceramic_vase_02")[(j + (s == "O") * 2) % 4], .25 + j * .385, -.13, .004, j * 67, solid=False)
        for i in range(3):
            for j in range(9):
                n, k = rnd.choice([("potted_plant_04", dict(scale=1.2)), ("blume:calathea_orbifolia_01", {}), ("blume:anthurium_botany_01", {}), ("blume:flower_gazania", {}), ("blume:flower_ursinia", {}), ("blume:periwinkle_plant", {}),
                                   ("blume:fern_02", {}), ("blume:flower_empodium", {}), ("blume:celandine_01", {})])
                W[s].p(n, a + .22 + j * .37, -.20 - i * .30, .82 - i * .30, rnd.uniform(0, 360), solid=False, **k)
    H.props += [["potted_plant_02", x1 - .55, 5.4, 0, 80, {}], ["potted_plant_01", (x0 + x1) / 2 + .2, 5.0, 0, 30, {}], ["watering_can_metal_01", (x0 + x1) / 2 - .5, 4.4, 0, 60, dict(mass=1.0)]]
    L = min(1.6, x1 - x0 - 1.5)
    o = Ort(H, x0 + .1 if H.P["right"] else x1 - .1 - L, 6.7)
    o.fix(piece(f"blumentheke_{L:.2f}", lambda: desk(L, .6, .92, "lack_salbei", "eiche", False), .002))
    o.p("CashRegister_01", .42, -.3, .96, 180)
    o.p("antique_ceramic_vase_01", L - .25, -.3, .96, 0, mass=1.5)
    lamps(H, r, "caged_hanging_light", 1.3, down=.6)


def barber(H, r, W, c):
    x0, y0, x1, y1 = r
    s = "O" if not H.P["right"] else "W"
    o = W[s]
    a0 = 1.3 if s == "W" else .9
    def console_():
        b = MeshBuilder()
        b.box(0, -.42, .78, 5.2, 0, .83, "marmor")
        for i in range(4):
            b.box(i * 1.72 + (0 if i == 0 else -.04 if i == 3 else -.02), -.38, 0, i * 1.72 + .04, 0, .78, "eiche_dunkel")
        b.box(0, -.02, .83, 5.2, 0, 1.05, "eiche_dunkel")
        return b
    o.fix(piece("friseurkonsole", console_, .003), a0)
    for i in range(3):
        x = a0 + .86 + i * 1.72
        o.fix(piece("friseurspiegel", lambda: mirror_glass(1.0, 1.35), .002), x, 0, 1.10, 0, False)
        for j in range(2):
            o.move(piece("friseurlade", lambda: drawer(.60, .16, .36, "eiche_dunkel"), .001), x - .62 + j * .62, -.40, .60, ("zug", 24))
        H.props.append(["BarberShopChair_01", *[round(v, 3) for v in o.at(x, -1.35, 0)], math.degrees(o.rot) + 180, {}])
        o.p("all_purpose_cleaner", x - .42, -.2, .832, 0, mass=.8, scale=.6)
        o.p("brass_vase_03", x + .42, -.2, .832, 0, mass=.5)
    q = W["W" if s == "O" else "O"]
    for i in range(3):
        q.p("SchoolChair_01", 2.2 + i * .62, -.42, 0, 0)
    q.p("side_table_01", 4.3, -.3, 0)
    q.p("office_notepads", 4.3, -.3, .55, 20, only=["_note_stack"], solid=False)
    q.p("hanging_picture_frame_02", 2.8, 0, 1.8, mode="wall")
    q.p("vintage_telephone_wall_clock", 5.0, 0, 1.6, mode="wall")
    o2 = Ort(H, (x0 + x1) / 2 - .6, 7.0)
    o2.fix(piece("friseurtheke", lambda: desk(1.5, .55, 1.0, "lack_petrol", "marmor", False), .002))
    o2.p("CashRegister_01", .5, -.28, 1.04, 180)
    H.props.append(["potted_plant_02", x0 + .6, 1.1, 0, 0, {}])
    lamps(H, r, "modern_ceiling_lamp_01", 1.6, down=.8)
    window_goods(H, [("brass_vase_01", .3, dict(scale=.7)), ("potted_plant_04", .3), ("antique_ceramic_vase_01", .35)])


def hotel(H, r, W, c):
    x0, y0, x1, y1 = r
    cx = (x0 + x1) / 2
    L = 3.2
    o = Ort(H, cx - L / 2, 6.5)
    o.fix(piece("rezeption", lambda: desk(L, .7, 1.08, "eiche_dunkel", "marmor"), .003))
    q = W["N"]
    q.fix(piece("schluesselbrett", key_rack, .001), cx - x0 - .62, -.0, 1.35, 0, False)
    o.p("vintage_oil_lamp", .3, -.35, 1.12)
    o.p("office_notepads", 1.5, -.35, 1.12, 8, only=["_yellow_pad"], solid=False)
    o.p("antique_ceramic_vase_01", 2.85, -.35, 1.12, 0, mass=1.5)
    q.p("wall_clock", cx - x0, 0, 2.7, mode="wall")
    for i, (a, d) in enumerate(((x0 + .75, 90), (x1 - .75, -90))):
        H.props += [["Sofa_01", a, 3.0, 0, d, dict(scale=1.2)]]
        s = 1 if d > 0 else -1
        H.props += [["coffee_table_round_01", a + s * 1.35, 3.0, .012, 0, dict(scale=.7)], ["brass_vase_01", a + s * 1.35, 3.0, .355, 0, dict(scale=.6, mass=1.5)],
                    ["ArmChair_01", a + s * 1.35, 4.35, .012, 0 + s * 10, {}]]
        H.rugs.append([min(a + s * .2, a + s * 2.4), 1.9, max(a + s * .2, a + s * 2.4), 4.9, "teppich"])
        H.props.append(["potted_plant_01", a - s * .15, 5.6, 0, i * 80, {}])
    H.props += [["vintage_suitcase", cx - 2.0, 5.55, 0, 10, {}], ["vintage_grandfather_clock_01", x0 + .35, 6.9, 0, 90, {}]]
    for s, y in (("W", 2.6), ("O", 4.8)):
        W[s].p("fancy_picture_frame_02", y, 0, 1.95, mode="wall", scale=1.2)
        W[s].p("ornate_mirror_01", y + 1.6 if s == "W" else y - 2.2, 0, 1.9, mode="wall", scale=1.2)
    H.lamps.append(["Chandelier_03", cx, 3.2, H.S["F"][1] - .32, 2.0, 8.0, 1.25])
    H.lamps.append(["modern_ceiling_lamp_01", cx, 6.0, H.S["F"][1] - .30, 1.2, 6.0, .8])


FRUIT = [("food_apple_01", .85, .085), ("lemon", 1.0, .075), ("food_pears_asian_01", .9, .09), ("food_avocado_01", 1, .085), ("food_kiwi_01", 1.0, .065), ("sweet_potato", 1.0, .10), ("food_pomegranate_01", 1.0, .095),
         ("yellow_onion", 1.0, .075), ("food_lime_01", 1.0, .06)]


def fruit_stand(o, n, seed, x=0.0, y=0.0):
    """Zwei Reihen schräg gestellter Kisten auf einem Gestell, jede mit einer Sorte gefüllt."""
    def frame(n=n):
        b = MeshBuilder()
        for i in (0, n * .66 - .04):
            b.box(i, -1.05, 0, i + .04, -1.01, .42, "kantholz")
            b.box(i, -.10, 0, i + .04, -.06, .92, "kantholz")
            b.prism([(-1.05, .38), (-1.05, .43), (-.05, .88), (-.05, .83)], [], i, i + .04, side(), "kantholz")
        for q in (-.95, -.55, -.12):
            zz = .43 + (q + 1.05) * .45
            b.box(0, q - .03, zz - .04, n * .66, q + .03, zz, "kantholz")
        return b
    o.fix(piece(f"obstgestell_{n}", frame, .003), x, y)
    tilt = math.atan(.45)
    rnd = random.Random(seed)
    for i in range(n):
        for j in range(2):
            px, py = x + i * .66 + .02, y - .08 - j * .50
            pz = .43 + (py - y + 1.05) * .45
            M = o.M @ Matrix.Translation((px, py, pz)) @ Matrix.Rotation(tilt, 4, "X")
            o.H.solid.append((piece("obstkiste", crate_slope, 0), M))
            name, sc, st = FRUIT[(i * 2 + j + seed) % len(FRUIT)]
            nx, ny = int(.56 / st), int(.36 / st)
            for a in range(nx):
                for c in range(ny):
                    q = M @ Matrix.Translation((.05 + st / 2 + a * st, -.38 + st / 2 + c * st + (a % 2) * .01, .075 + rnd.uniform(0, .02)))
                    o.H.fruit.append([name, *[round(v, 3) for v in q.translation], rnd.randrange(360), sc])


def grocer(H, r, W, c):
    x0, y0, x1, y1 = r
    s1, s2 = ("W", "O")
    fruit_stand(W[s1], 6, 1, 1.3 if s1 == "W" else 1.0)
    fruit_stand(W[s2], 5, 4, 2.6)
    rnd = random.Random(2)
    q = W["N"]
    a, L = (.1, x1 - x0 - 1.6) if H.P["right"] else (1.45, x1 - x0 - 1.6)
    q.fix(piece(f"krämerregal_{L:.2f}", lambda: wall_shelf(L, 2.4, .32, "lack_taube", 6, .4), .002), a)
    shelf_props(Ort(H, *q.at(a), 0), L, 2.4, 6, .32, [("long_life_food", dict(scale=1), .20), ("russian_food_cans_01", {}, .45), B("alsace"), ("ceramic_vase_02", dict(scale=.8), .2), ("wicker_basket_01", dict(scale=.6), .3)], rnd, .4)
    o = Ort(H, x0 + (1.0 if H.P["right"] else 1.6), 6.6)
    o.fix(piece("kraemertheke", lambda: desk(1.9, .6, .95, "lack_taube", "eiche", False), .002))
    o.p("CashRegister_01", .5, -.3, .99, 180)
    o.p("wicker_basket_01", 1.3, -.3, .99)
    o.p("bananas", 1.3, -.3, 1.02, 40, solid=False)
    for i in range(3):
        H.props.append(["wooden_crate_02", x0 + 2.6 + i * .1, 3.4, .0 + i * .0, i * 20, {}]) if i == 0 else None
    for k, at in ((s1, 2.0), (s2, 2.9)):                       # Wandborde mit Vorräten über den Ständen
        bo = Ort(H, *W[k].at(at, 0, 1.55), W[k].rot)
        bo.fix(piece("vorratsbord", lambda: wall_shelf(2.6, .80, .22, "lack_taube", 2, 0), .002))
        shelf_props(bo, 2.6, .80, 2, .22, [("long_life_food", dict(scale=1), .20), ("russian_food_cans_01", {}, .45), ("ceramic_vase_02", dict(scale=.8), .2), B("alsace")], rnd)
        H.props.append(["wicker_basket_02", *[round(v, 3) for v in W[k].at(at + .6, -.55, 0)], 0, {}])
    out = Ort(H, 0, -.12)                                      # Stände vor dem Laden
    for w in H.S["eg"]:
        if w["a"] == "fenster":
            fruit_stand(out, max(2, int(w["w"] / .66)), 3, w["x"] - int(w["w"] / .66) * .33, 0)
    lamps(H, r, "hanging_industrial_lamp", 1.5)


def carpenter(H, r, W, c):
    x0, y0, x1, y1 = r
    cx = (x0 + x1) / 2
    for i, (x, y, q) in enumerate(((cx - 1.0, 3.6, 0), (cx - .4, 5.9, math.pi))):
        o = Ort(H, x, y, 0, 0)
        o.fix(piece("werkbank", workbench, .004))
        o.p("bench_vice_01", .25, -.62, .87, 0)
        for n, a, b_, d, k in ((("hand_plane_no4", .8, -.4, 80, {}), ("wooden_hammer_01", 1.2, -.3, 40, {}), ("handsaw_wood", 1.55, -.45, 10, {})), (("vintage_hand_drill", .7, -.35, 30, {}), ("screwdrivers_02", 1.2, -.4, 0, dict(solid=False)), ("hand_plane_no4", 1.6, -.3, 120, {})))[i]:
            o.p(n, a, b_, .87, d, **({"mass": 1.0} | k if "solid" not in k else k))
    W["W"].fix(piece("bretterstapel", planks, .002), 1.4)
    W["W"].fix(piece("bretterstapel", planks, .002), 3.2)
    W["O"].p("drill_press_01", 1.2, -.45, 0)
    W["O"].p("metal_tool_chest", 2.6, -.4, 0)
    W["O"].fix(piece("werkregal", lambda: wall_shelf(2.2, 2.1, .4, "kiefer", 5, .12, False), .002), 3.4)
    shelf_props(Ort(H, *W["O"].at(3.4), W["O"].rot), 2.2, 2.1, 5, .4, [("metal_toolbox", dict(scale=.8), .5), ("cardboard_box_01", dict(scale=.6), .42), ("wooden_bucket_01", dict(scale=.7), .35), ("metal_jerrycan", dict(scale=.6), .3)], random.Random(4), .12)
    H.props += [["wooden_stool_01", cx - .2, 2.6, 0, 0, dict(mass=3.0)], ["painted_wooden_chair_02", cx + 1.0, 2.0, 0, 200, dict(mass=4.0, scale=.8)], ["Rockingchair_01", x1 - 1.0, 1.4, 0, 200, {}]]
    for i in range(3):
        H.w(piece(f"tischbein_{i}", lambda: mo.table(1.2 - i * .2, .6, .5, "eiche", "eiche"), .003), x0 + 1.1, 7.2 - i * .0, i * .505) if i == 0 else None
    lamps(H, r, "hanging_industrial_lamp", 1.7)


def brasserie(H, r, W, c):
    x0, y0, x1, y1 = r
    L = x1 - x0 - 2.4
    a = x0 + .6 if H.P["right"] else x1 - .6 - L
    o = Ort(H, a, 6.7)
    o.fix(piece(f"bar_{L:.2f}", lambda: desk(L, .65, 1.10, "lack_wein", "kupfer"), .003))
    q = Ort(H, a, 8.2)
    q.fix(piece(f"rueckbar_{L:.2f}", lambda: wall_shelf(L, 2.6, .34, "eiche_dunkel", 5, .9, True, "spiegel"), .002))
    shelf_props(q, L, 2.6, 5, .34, [B("bordeaux"), B("champagne"), B("alsace"), B("burgundy"), ("tea_set_01", dict(only=["cup_small_01"]), .13), ("brass_goblets", dict(scale=.8), .5)], random.Random(8), .9)
    for i in range(int(L / .85)):
        H.props.append(["bar_chair_round_01", a + .5 + i * .85, 5.55, 0, i * 40, dict(mass=5.0)])
    o.p("CashRegister_01", L - .5, -.3, 1.14, 180)
    n = 0
    for y in (1.7, 3.7):
        for i in range(max(2, int((x1 - x0) / 2.1))):
            x = x0 + 1.05 + i * (x1 - x0 - 2.1) / (max(2, int((x1 - x0) / 2.1)) - 1)
            if any(abs(x - e["x"]) < 1.0 and "tuer" in e["a"] for e in H.S["eg"]):
                continue
            H.props.append(["round_wooden_table_02", x, y, 0, n * 40, {}])
            for s in (-1, 1):
                H.props.append(["dining_chair_02", x + s * .64, y, 0, -90 * s, dict(mass=5.0)])
            H.props += [["wine_bottles_01", x + .1, y + .1, .752, 0, dict(only=[("bordeaux", "alsace")[n % 2]], mass=1.2)], ["tea_set_01", x - .12, y - .1, .752, 0, dict(only=["plate_large_circular_03"], solid=False)],
                        ["brass_candleholders", x - .05, y + .14, .752, n * 30, dict(only=["_01"], solid=False)]]
            n += 1
    for s in ("W", "O"):
        W[s].p("ornate_mirror_01", 3.0, 0, 1.9, mode="wall", scale=1.35)
        W[s].p("fancy_picture_frame_01", 4.6, 0, 1.9, mode="wall")
        W[s].p("hanging_picture_frame_03", 1.6, 0, 1.9, mode="wall")
    lamps(H, r, "hanging_industrial_lamp", 1.3)


def clocks(H, r, W, c):
    x0, y0, x1, y1 = r
    s, q = W["W"], W["O"]
    s.p("vintage_grandfather_clock_01", 1.5, -.24, 0)
    s.p("chinese_cabinet", 2.7, -.30, 0, 0)
    s.p("vintage_grandfather_clock_01", 3.8, -.24, 0)
    s.p("vintage_cabinet_01", 4.95, -.35, 0)
    q.p("vintage_cabinet_01", 2.0, -.35, 0)
    q.p("ClassicConsole_01", 3.7, -.25, 0)
    q.p("mantel_clock_01", 3.6, -.2, .80)
    q.p("vintage_grandfather_clock_01", 5.4, -.24, 0)
    for i, (n, z) in enumerate((("wall_clock", 1.9), ("vintage_telephone_wall_clock", 1.7), ("wall_clock", 2.5), ("ornate_mirror_01", 1.9))):
        q.p(n, 3.1 + i * .55, 0, z + .1, mode="wall") if i < 3 else s.p(n, 4.4, 0, 2.1, mode="wall")
    k0 = .35 if H.P["right"] else 1.75                         # Uhrenwand hinter der Theke
    for i in range(9):
        W["N"].p(("wall_clock", "vintage_telephone_wall_clock", "wall_clock")[i % 3], k0 + (i % 5) * .46 + (i // 5) * .22, 0, 1.75 + (i // 5) * .52, mode="wall", scale=(1.0, 1.0, 1.3)[i % 3])
    for y, n in ((1.05, "mantel_clock_01"), (4.45, "alarm_clock_01")):
        q.p("wooden_stool_01", y, -.3, 0)
        q.p(n, y, -.3, .439, 0, solid=False)
    L = x1 - x0 - 1.6
    o = Ort(H, x0 + (.15 if H.P["right"] else 1.45), 6.9)
    o.fix(piece(f"uhrentheke_{L:.2f}", lambda: desk(L, .55, .80, "eiche_dunkel", "eiche_dunkel", False), .002))
    o.fix(piece(f"uhrenvitrine_{L - .8:.2f}", lambda: vitrine(L - .8, .45, .26), 0), .1, -.05, .84)
    for i in range(int((L - 1) / .22)):
        o.p(("vintage_pocket_watch", "mantel_clock_01", "alarm_clock_01", "vintage_pocket_watch")[i % 4], .25 + i * .22, -.27, .863, 0, solid=False, scale=.6 if i % 4 == 1 else 1)
    o.p("CashRegister_01", L - .35, -.28, .84, 180, scale=.9)
    H.props += [["marble_bust_01", x0 + .7, 1.3, .0, 30, {}], ["dutch_ship_medium", (x0 + x1) / 2, 3.4, .75, 80, dict(scale=.03, solid=False)]]
    H.w(piece("tisch_antik", lambda: mo.table(1.0, .6, .75, "eiche_dunkel", "eiche_dunkel"), .003), (x0 + x1) / 2, 3.4, 0, HALF)
    window_goods(H, [("mantel_clock_01", .36), ("brass_candleholders", .30, dict(only=["_02"], scale=.7)), ("bronze_whale_statue", .32, dict(scale=.25)), ("antique_ceramic_vase_01", .3), ("alarm_clock_01", .16)])
    lamps(H, r, "modern_ceiling_lamp_01", 1.3, down=.8)


def pharmacy(H, r, W, c):
    x0, y0, x1, y1 = r
    q = W["N"]
    n, m = int((x1 - x0 - 1.6) / .30), 6
    a = .1 if H.P["right"] else 1.45
    def body():
        b = MeshBuilder()
        b.box(0, -.40, 0, n * .30 + .04, -.38, .08, "schmiedeeisen")
        b.box(0, -.02, .08, n * .30 + .04, 0, 2.6, "eiche")
        for i in range(n + 1):
            b.box(i * .30, -.40 if i in (0, n) else -.396, .08, i * .30 + .02, -.02, 1.28, "eiche")
        for j in range(m + 1):
            b.box(.02, -.396, .08 + j * .20 - .0, n * .30, -.02, .08 + j * .20 + .014, "eiche")
        b.box(-.02, -.43, 1.28, n * .30 + .06, 0, 1.31, "marmor")
        for z in (1.65, 1.97, 2.29, 2.58):
            b.box(.0, -.26, z, n * .30 + .04, -.02, z + .022, "eiche")
        for x in (0, n * .30 + .02):
            b.box(x, -.26, 1.31, x + .02, -.02, 2.6, "eiche")
        return b
    q.fix(piece("apothekerschrank", body, .001), a)
    for i in range(n):
        for j in range(m):
            q.move(piece("apothekerlade", lambda: drawer(.274, .18, .34, "eiche"), 0), a + .023 + i * .30, -.392, .097 + j * .20, ("zug", 26))
    rnd = random.Random(6)
    for z in (1.31, 1.672, 1.992, 2.312):
        x = a + .12
        while x < a + n * .30:
            k, o_, w = rnd.choice([("chemistry_set", dict(only=["_bottle_dark_a"]), .12), ("chemistry_set", dict(only=["_beaker_med"]), .13), ("multi_cleaner_bottle", dict(scale=.7), .16), ("medical_box", dict(scale=.6), .34), ("ceramic_vase_02", dict(scale=.75), .17), ("brass_vase_03", {}, .13)])
            q.p(k, x + w / 2, -.15, z, 0, solid=False, **o_)
            x += w + .04
    L = x1 - x0 - 2.4
    o = Ort(H, x0 + 1.2, 6.4)
    o.fix(piece(f"apotheke_theke_{L:.2f}", lambda: desk(L, .6, 1.0, "lack_weiss", "marmor", False), .002))
    o.p("CashRegister_01", .5, -.3, 1.04, 180)
    o.p("vintage_microscope", L - .4, -.3, 1.04, 160)
    o.p("medical_tape", L * .55, -.35, 1.04, 0, solid=False)
    for s, z0 in (("W", 1.3), ("O", 1.6)):
        W[s].fix(piece("apothekenregal", lambda: wall_shelf(3.4, 2.1, .34, "lack_weiss", 5, .3), .002), z0)
        shelf_props(Ort(H, *W[s].at(z0), W[s].rot), 3.4, 2.1, 5, .34, [("medical_box", dict(scale=.7), .42), ("all_purpose_cleaner", dict(scale=.75), .17), ("multi_cleaner_bottle", dict(scale=.8), .18), ("medical_tape", {}, .3), ("plastic_bottle_gallon", {}, .3)][:4], rnd, .3)
    H.props += [["wheelchair_01", x1 - 1.0, 1.2, 0, 200, {}], ["potted_plant_02", x0 + .6, 1.0, 0, 0, {}]]
    lamps(H, r, "modern_ceiling_lamp_01", 1.8, down=.8)


def toys(H, r, W, c):
    x0, y0, x1, y1 = r
    rnd = random.Random(12)
    st = [("rubber_duck_toy", dict(scale=.8), .24), ("football", dict(only=["inflated"]), .27), ("dutch_ship_medium", dict(scale=.018), .50), ("chess_set", dict(scale=.7), .42), ("carved_wooden_elephant", {}, .30),
          ("gaming_console", dict(scale=.8), .32), ("bronze_whale_statue", dict(scale=.22), .30), ("dirty_football", {}, .27), ("boombox", dict(scale=.5), .42), ("klotz", {}, .30), ("klotz", {}, .30), ("horse_statue_01", {}, .22)]
    for s, a, L in (("W", 1.2, 5.4), ("O", .3, 5.4)):
        col = "lack_rot" if s == "W" else "lack_blau"
        W[s].fix(piece(f"spielregal_{s}", lambda: wall_shelf(L, 2.4, .40, col, 5, .25, True, "lack_creme"), .002), a)
        shelf_props(Ort(H, *W[s].at(a), W[s].rot), L, 2.4, 5, .40, st, rnd, .25)
    cx = (x0 + x1) / 2
    H.w(piece("spieltisch", lambda: mo.table(1.6, 1.0, .55, "kiefer", "lack_rot"), .003), cx, 3.4, 0)
    H.props += [["klotz", cx - .5 + i * .33, 3.3 + (i % 2) * .25, .552, i * 30, dict(solid=False)] for i in range(4)]
    H.props += [["concrete_cat_statue", x0 + .6, 7.4, 0, 60, {}]]
    o = Ort(H, cx - .8, 6.5)
    o.fix(piece("spieltheke", lambda: desk(1.7, .6, .9, "lack_ocker", "eiche", False), .002))
    o.p("CashRegister_01", .5, -.3, .94, 180)
    o.p("rubber_duck_toy", 1.3, -.3, .94, 200, mass=.1)
    lamps(H, r, "modern_ceiling_lamp_01", 1.7, down=.8)
    window_goods(H, [("rubber_duck_toy", .24, dict(scale=.8)), ("dutch_ship_medium", .55, dict(scale=.022)), ("football", .26, dict(only=["inflated"])), ("carved_wooden_elephant", .3), ("klotz", .3)])
    H.rugs.append([cx - 1.2, 2.5, cx + 1.2, 4.3, "teppich_rot"])


def cinema(H, r, W, c):
    x0, y0, x1, y1 = r
    cx = (x0 + x1) / 2
    n = int((x1 - x0 - 2.6) / .60)
    for row in range(5):
        y = 6.0 + row * .98                                   # Blick nach hinten (Leinwand an der Rückwand)
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * .60
            o = Ort(H, x, y - .55, 0, math.pi)
            o.fix(piece("kinositz", cinema_seat, 0))
            o.move(piece("kinoklappe", cinema_flap, 0), 0, -.10, .43, ("kipp", 78))
    H.w(piece("leinwandrahmen", lambda: _screen(6.4, 2.7), .003), cx, y1 - .05, 1.55)
    H.props.append(["film", cx, y1 - .135, 2.9, 0, dict(w=6.2, h=2.6)])
    for s in (-1, 1):                                         # Vorhänge neben der Leinwand
        me = piece("kinovorhang", lambda: curtain(1.5, 4.3, 3, 9, "samt_rot", .05), 0)
        H.z(me, cx + (3.25 if s > 0 else -4.75), y1 - .25, 4.55)
    o = Ort(H, cx - 1.5, 3.35)
    o.fix(piece("kinokasse", lambda: desk(3.0, .55, 1.0, "lack_wein", "marmor"), .002))
    o.p("CashRegister_01", .5, -.28, 1.04, 180)
    o.p("filmstrip_projector_8mm", 2.6, -.28, 1.04, 30)
    o.p("vintage_microwave", 1.7, -.25, 1.04, 180, scale=.5)
    for i, x in enumerate((x0 + .02, x1 - .02)):
        poster(H, f"gemaelde_{(1, 5)[i]}", x, (4.4, 2.0)[i], 1.7, .95, 1.3, 90 if i == 0 else -90)
    H.props += [["potted_plant_01", x1 - .7, .95, 0, 0, {}], ["Megaphone_01", cx + .2, 3.05, 1.04, 200, {}]]
    zc = H.S["F"][1] - .30
    for i, x in enumerate((cx - 2.45, cx + 2.45)):            # Plakate neben der Kasse
        poster(H, f"gemaelde_{(6, 3)[i]}", x, 3.6, 1.9, .95, 1.35, 0)
    H.lamps += [["Chandelier_03", cx + d, 1.9, zc, 2.0, 7.5, 1.25] for d in (0, -3.3, 3.3)]
    H.lights = [[x0 + .4, 7.0, 3.6, .45, 5.0], [x1 - .4, 7.0, 3.6, .45, 5.0]]


def _screen(w, hh):
    b = MeshBuilder()
    b.box(-w / 2, -.04, 0, w / 2, 0, hh, "lack_schwarz")
    b.sweep(rect(-w / 2, 0, w / 2, hh), [(0, 0), (0, .08), (.06, .08), (.06, 0)], front(), "lack_schwarz", closed=True)
    b.box(-w / 2 + .06, -.045, .06, w / 2 - .06, -.04, hh - .06, "leinwand")
    return b


SHOPS = dict(baeckerei=bakery, buch=bookshop, wein=wine, blumen=flowers, friseur=barber, hotel=hotel, gemuese=grocer, schreiner=carpenter, brasserie=brasserie, uhren=clocks, apotheke=pharmacy, spielzeug=toys, kino=cinema)


# ---- Wohnungen im 1. OG -----------------------------------------------------------------------------------------
STILE = [
    dict(sofa=("sofa_03", 1.0), tisch=("modern_coffee_table_01", 1.0), sessel="modern_arm_chair_01", schrank="modern_wooden_cabinet", stuhl="dining_chair_02", bett=("eiche", "stoff_leinen"), front="lack_kueche", platte="marmor", teppich="teppich_blau"),
    dict(sofa=("Sofa_01", 1.25), tisch=("ClassicConsole_01", .8), sessel="ArmChair_01", schrank="chinese_cabinet", stuhl="SchoolChair_01", bett=("eiche_dunkel", "stoff_rot"), front="lack_creme", platte="eiche", teppich="teppich"),
    dict(sofa=("sofa_02", 1.1), tisch=("industrial_coffee_table", .72), sessel="mid_century_lounge_chair", schrank="drawer_cabinet", stuhl="metal_stool_02", bett=("lack_schwarz", "stoff_ocker"), front="lack_schwarz", platte="eiche", teppich="teppich_rot"),
    dict(sofa=("vintage_day_bed", 1.0), tisch=("coffee_table_round_01", .8), sessel="Rockingchair_01", schrank="vintage_cabinet_01", stuhl="painted_wooden_chair_01", bett=("lack_weiss", "stoff_sterne"), front="lack_taube", platte="eiche", teppich="teppich_blau"),
]


def flat(H):
    P, z, S = H.P, H.S["F"][1], H.S
    st = STILE[S.get("stil", 0)]
    rnd = random.Random(H.name + "w")
    r = P["living"]
    W = walls(H, r, z)
    x0, y0, x1, y1 = r
    w = x1 - x0
    zc = S["F"][2] - .30 if len(S["F"]) > 2 else S["top"] - .25
    inn, out = ("O", "W") if P["right"] else ("W", "O")      # Wand zum Flur / Brandwand
    # Küchenzeile an der Rückwand neben den Türen oder an der Brandwand
    m, L = st["front"], 2.4
    kd = W[out]
    a = (y1 - y0) - L - .15 if out == "W" else .15
    k = Ort(H, *kd.at(a, 0, 0), kd.rot)
    kitchen_run(H, k, m, st["platte"], S.get("fliese_k", "fliesen"))
    k.p("electric_stove", 1.50, -.30, 0)
    k.p("brass_pot_01", 1.45, -.28, .865, 0, mass=1.2, scale=.8)
    k.p("vintage_electric_kettle", .75, -.3, .905, 40, mass=1.0)
    k.p("wooden_cutting_board", 2.05, -.3, .905, 10, mass=.6)
    sgn = 1 if out == "W" else -1
    ox = x0 if out == "W" else x1
    tx, ty = ox + sgn * 1.75, y1 - 1.35
    if w >= 4.2:
        H.w(piece("esstisch_" + m, lambda: mo.table(1.2, .8, .75, st["platte"] if st["platte"] != "marmor" else "eiche", "eiche"), .003), tx, ty, z, HALF)
        for dx, dy, d in ((-.62, -.25, 90), (.62, -.25, -90), (.62, .30, -90)):
            H.props.append([st["stuhl"], tx + dx, ty + dy, z, d, dict(mass=4.0)])
        H.props += [["wooden_bowl_01", tx, ty, z + .752, 0, dict(mass=.5)], ["food_apple_01", tx + .03, ty, z + .79, 0, dict(mass=.15, scale=.85)]]
        H.lamps.append(["hanging_industrial_lamp" if S.get("stil", 0) == 2 else "modern_ceiling_lamp_01", tx, ty, z + zc - S["F"][1], 1.2, 6.0, 1.2 if S.get("stil", 0) == 2 else .8])
    # Sitzgruppe vorn an der Brandwand
    sy = y0 + 1.65
    kw = W[out]
    sx = (sy - y0) if out == "W" else (y1 - sy)
    kw.p(st["sofa"][0], sx, -.52, 0, 0, scale=st["sofa"][1])
    cx = ox + sgn * 1.95
    H.props.append([st["tisch"][0], cx, sy, z + .012, 90, dict(scale=st["tisch"][1])])
    if w > 4.2:
        H.props.append([st["sessel"], ox + sgn * 3.15, sy + .5, z + .012, -90 * sgn - 15, {}])
    H.rugs.append([min(ox + sgn * 1.0, ox + sgn * min(3.6, w - .4)), sy - 1.05, max(ox + sgn * 1.0, ox + sgn * min(3.6, w - .4)), sy + 1.25, st["teppich"], z])
    for i, n in enumerate(("hanging_picture_frame_01", "fancy_picture_frame_01", "hanging_picture_frame_03")):
        kw.p(n, sx - .75 + i * .75, 0, 1.75 + (i % 2) * .1, mode="wall")
    iw = W[inn]                                               # Schrank an der Flurwand zwischen den Türen (y 4,0 bis 6,1)
    u = lambda y: (y - y0) if inn == "W" else (y1 - y)
    iw.p("wooden_bookshelf_worn", u(1.55), -.22, 0, 0)
    iw.p("buecher", u(1.55), -.22, 0, 0, seed=rnd.randrange(99))
    iw.p(st["schrank"], u(5.0), -.30, 0, 0, **({"scale": .8} if st["schrank"] in ("chinese_cabinet",) else {}))
    H.props.append(["potted_plant_01" if w > 4.2 else "potted_plant_02", ox + sgn * .5, y0 + .5, z, rnd.randrange(360), {}])
    H.lamps.append(["modern_ceiling_lamp_01", ox + sgn * w * .5, y0 + 2.2, zc, 1.3, 7.0, .8])
    # Schlafzimmer
    r = P["bed"]
    bw = 1.4 if r[2] - r[0] > 2.6 else 1.2
    wd, cv = st["bett"]
    by = 10.1
    bx = r[0] if P["right"] else r[2]
    H.w(piece(f"bett_{bw}_{wd}_{cv}", lambda: mo.bed(bw, 1.95, wd, cv, "stoff_weiss", .95, 3), .003), bx, by, z, HALF if P["right"] else -HALF)
    s = 1 if P["right"] else -1
    H.props += [["ClassicNightstand_01", bx + s * .28, by - bw / 2 - .38, z, 90 * s, {}], ["desk_lamp_arm_01", bx + s * .28, by - bw / 2 - .38, z + .70, 90 * s, dict(scale=.6)]]
    far = r[2] if P["right"] else r[0]
    if P["wide"]:
        H.props.append(["painted_wooden_cabinet_02" if S.get("stil", 0) == 3 else "drawer_cabinet", far - s * .34, 10.3, z, -90 * s, dict(scale=.8 if S.get("stil", 0) == 3 else 1)])
    poster(H, f"gemaelde_{1 + rnd.randrange(6)}", bx + s * .015, by, z + 1.75, .9, .66, 90 * s)
    H.lamps.append(["modern_ceiling_lamp_01", (r[0] + r[2]) / 2, 9.3, zc, 1.1, 5.5, .8])
    # Bad
    r = P["bath"]
    if P["wide"]:
        o = walls(H, r, z)
        wall_o = o["W" if P["right"] else "O"]
        depth = r[3] - r[1]
        if S.get("stil", 0) % 2 == 0:
            H.w(piece("wanne", mo.bathtub, 0), (r[0] + r[2]) / 2 - .02, r[3] - .47, z)
        else:
            mo.set_shower(H, r[0] + .012, r[3] - .01, z, "")
        inner = o["O" if P["right"] else "W"]
        q = lambda y: (depth - y) if P["right"] else y
        inner.fix(piece("waschbecken", mo.washbasin, 0), q(2.0) if P["right"] else 2.0, -.013)
        inner.fix(piece("toilette", mo.toilet, 0), q(1.15) if P["right"] else 1.15, -.013)
        inner.p("ornate_mirror_01", q(2.0) if P["right"] else 2.0, -.013, 1.8, mode="wall")
        H.lamps.append(["modern_ceiling_lamp_01", (r[0] + r[2]) / 2, 9.2, zc, 1.0, 4.5, .8])
        r = P["small"]                                        # Arbeitszimmer
        o = walls(H, r, z)
        q = o["O" if P["right"] else "W"]
        d = r[3] - r[1]
        u = lambda y: (d - y) if P["right"] else y
        q.p("painted_wooden_table", u(2.4), -.34, 0)
        q.p("classic_laptop", u(2.4), -.34, .965)
        q.p("desk_lamp_arm_01", u(1.85), -.25, .965, 0, scale=.6)
        q.p("SchoolChair_01", u(2.4), -1.0, 0, 180, mass=4.0)
        q.p("steel_frame_shelves_01", u(4.4), -.28, 0, 0, scale=.1)
        q.p("cardboard_box_01", u(4.2), -.28, .642, 5, scale=.7)
        q.p("vintage_suitcase", u(4.6), -.28, 1.147, 0, only=["_02_bottom", "_02_clasp", "_02_handle", "_02_top"], scale=.8)
        H.lamps.append(["modern_ceiling_lamp_01", (r[0] + r[2]) / 2, 3.0, zc, 1.0, 5.5, .8])
    else:
        o = walls(H, r, z)
        q = o["O" if P["right"] else "W"]
        d = r[3] - r[1]
        u = lambda y: (d - y) if P["right"] else y
        q.fix(piece("wanne", mo.bathtub, 0), u(4.3), -.47)
        q.fix(piece("waschbecken", mo.washbasin, 0), u(2.4), -.01)
        q.fix(piece("toilette", mo.toilet, 0), u(1.5), -.01)
        q.p("ornate_mirror_01", u(2.4), 0, 1.8, mode="wall")
        H.lamps.append(["modern_ceiling_lamp_01", (r[0] + r[2]) / 2, 3.2, zc, 1.0, 5.5, .8])


def kitchen_run(H, k, m, top, tiles):
    """Kurze Küchenzeile 2,4 m: Unterschränke mit beweglichen Fronten, Lücke für den Herd bei 1,2 bis 1,8 m."""
    d = .58
    for x, w, kind in ((0, .6, "l"), (.6, .6, "lade"), (1.8, .6, "r")):
        p = k.at(x, 0, 0)
        h.base_unit(H, *p, k.rot, w, .86, d, m, kind)
    for x, w, kind in ((0, .6, "l"), (.6, .6, "r"), (1.8, .6, "r")):
        k.fix(piece(f"haenge_{m}_{w:.2f}", lambda: carcass(w, .80, .32, m, shelves=(.36, .68)), .001), x, 0, 1.45)
        k.move(piece(f"haengefront_{m}_{w:.2f}_{kind}", lambda: front_panel(w, .80, m, kind), .0015), x if kind == "l" else x + w, -.32, 1.45, ("dreh", -100 if kind == "l" else 100))

    def tops():
        b = MeshBuilder()
        for a, c in ((-.02, 1.195), (1.805, 2.42)):
            b.box(a, -d - .035, .86, c, 0, .90, top)
        b.box(-.02, -.012, .90, 2.42, 0, 1.45, tiles)
        b.box(1.2, -.012, 1.45, 1.8, 0, 2.25, tiles)
        b.prism([(1.22, 1.55), (1.78, 1.55), (1.78, 1.62), (1.64, 1.9), (1.36, 1.9), (1.22, 1.62)], [], 0, .46, front(), "edelstahl")
        b.box(1.38, -.28, 1.9, 1.62, 0, 2.6, "edelstahl")
        b.box(.08, -.50, .895, .52, -.10, .906, "porzellan")
        b.box(.11, -.46, .905, .49, -.14, .908, "schmiedeeisen")
        b.tube([(.3, -.07, .9), (.3, -.07, 1.14)] + [(.3, -.16 + .09 * math.cos(a), 1.14 + .09 * math.sin(a)) for a in (.5, 1, 1.57, 2.1, 2.6, 3.14)] + [(.3, -.25, 1.08)], .011, "messing", 8)
        return b
    k.fix(piece(f"zeile_{top}_{tiles}", tops, .001))


def storeroom(H):
    r = H.P["store"]
    W = walls(H, r)
    n = W["N"]
    w = r[2] - r[0]
    rnd = random.Random(H.name + "l")
    for i in range(max(1, int((w - .4) / 1.35))):
        n.p("steel_frame_shelves_01", .75 + i * 1.3, -.32, 0, 0, scale=.1)
        for z in (.135, .642):
            n.p("cardboard_box_01", .55 + i * 1.3, -.32, z, rnd.uniform(-8, 8), scale=.7)
        n.p(rnd.choice(["wicker_basket_01", "brass_pot_01", "ceramic_vase_01"]), .85 + i * 1.3, -.32, 1.147)
    n.p("wooden_crate_01", w - .6, -1.6, 0, 90, mass=5.0)
    H.lamps.append(["hanging_industrial_lamp", (r[0] + r[2]) / 2, 9.9, H.S["F"][1] - .30, 1.0, 5.0, 1.4])


def fit(H):
    H.props, H.lamps, H.rugs, H.fruit, H.lights = [], [], [], [], []
    r = H.P["shop"]
    SHOPS[H.S["laden"]](H, r, walls(H, r), None)
    if H.P.get("kino"):
        return
    storeroom(H)
    flat(H)
    x = (H.P["hall"][0] + H.P["hall"][2]) / 2
    H.lamps.append(["modern_ceiling_lamp_01", x, 3.4, H.S["F"][1] - .30, 1.0, 6.0, .8])
    for k in range(1, len(H.S["F"])):
        z = H.S["F"][k + 1] - .30 if k + 1 < len(H.S["F"]) else H.S["top"] - .25
        H.lamps.append(["modern_ceiling_lamp_01", x, 6.5, z, 1.0, 5.5, .8])
