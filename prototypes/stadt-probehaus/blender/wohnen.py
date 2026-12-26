"""Feste Einbauten der Wohnungen im 2. OG (Familie) und 3. OG (Malerin). Lose Einrichtung setzt src/wohnungen.gd."""
import math

import house as h
import moebel as m
from kit import *  # noqa: F401,F403

HALF = math.pi / 2


def family(H, z):
    P = H.put
    # Wohnküche
    m.set_fridge(H, 8.05, 5.69, z, 0, "emaille_mint")
    P(h.piece("tisch_familie", lambda: m.table(1.9, .92, .75, "kiefer", "lack_weiss"), .004), 9.1, 2.55, z, HALF)
    # Kinderzimmer
    P(h.piece("etagenbett", m.bunk_bed, .003), 12.18, 5.84, z)
    m.set_play_shelf(H, 11.55, .62, z, HALF)
    m.set_toy_chest(H, 14.27, 3.2, z, -HALF)
    P(h.piece("zimmerschaukel", lambda: m.rope_swing(2.55), .003), 12.75, 2.7, z + 3.1, move=("pendel", 18))
    # Elternzimmer
    P(h.piece("bett_eltern", lambda: m.bed(1.6, 2.0, "eiche", "stoff_leinen", "stoff_weiss", 1.05, 2), .004), 11.38, 9.75, z, -HALF)
    h.wardrobe(H, z, 9.75, 7.65, math.pi, "lack_weiss")
    # Bad
    P(h.piece("wanne", None), .80, 10.55, z, HALF)
    P(h.piece("waschbecken", None), 3.885, 9.75, z, -HALF)
    P(h.piece("toilette", None), 3.885, 8.75, z, -HALF)
    m.set_washer(H, .345, 8.35, z, HALF)
    P(h.piece("handtuch", None), .435, 9.05, z + 1.4, HALF)
    P(h.piece("handtuchstange", rail), .33, 9.27, z + 1.4, HALF)


def rail():
    b = MeshBuilder()
    b.tube([(-.32, .0, 0), (-.32, -.09, 0), (.32, -.09, 0), (.32, .0, 0)], .009, "messing", 10)
    return b


def studio(H, z):
    P = H.put
    P(h.piece("arbeitstisch_atelier", lambda: m.table(2.4, 1.0, .86, "bretter_boden", "schmiedeeisen", True), .004), 5.0, 3.25, z)
    m.set_plan_chest(H, .33, 3.0, z, HALF)
    for x, y, r in ((2.45, 1.75, .35), (6.45, 1.75, -.75), (2.1, 4.9, 2.5)):
        P(h.piece("staffelei", m.easel, .002), x, y, z, r)
    P(h.piece("leinwandregal", canvas_rack, .003), .34, 6.4, z, HALF)
    P(h.piece("tisch_loft", lambda: m.table(1.7, .85, .75, "eiche_dunkel", "schmiedeeisen", True), .004), 10.0, 2.45, z, HALF)
    m.set_fridge(H, 7.98, 5.69, z, 0, "emaille_rot")
    m.set_piano(H, 14.27, 3.3, z, -HALF)
    P(h.piece("notenregal", lambda: m.shelf(1.2, 1.9, .30, "eiche_dunkel", 6, .06), .002), 11.545, .70, z, HALF)
    # Schlafzimmer, Dunkelkammer, Bad
    P(h.piece("bett_atelier", lambda: m.bed(1.4, 2.0, "eiche_dunkel", "stoff_ocker", "stoff_leinen", .75, 7), .004), 4.06, 9.35, z, HALF)
    P(h.piece("labortisch", lab_bench, .003), 11.385, 7.95, z, 0)
    P(h.piece("vergroesserer", m.enlarger, .002), 11.33, 10.9, z + .90, -HALF)
    for i, c in enumerate(("lack_rot", "porzellan", "lack_grau")):
        P(h.piece("schale_" + c, lambda: m.tray(.42, .34, c), .002), 10.86, 8.35 + i * .46, z + .90, 0)
    P(h.piece("waescheleine", lines, 0), 9.4, 9.0, z)
    m.set_shower(H, .33, 11.57, z, "fliesen_gruen")
    P(h.piece("waschbecken", None), 3.885, 9.9, z, -HALF)
    P(h.piece("toilette", None), 3.885, 8.75, z, -HALF)
    P(h.piece("handtuch", None), .435, 9.05, z + 1.4, HALF)
    P(h.piece("handtuchstange", None), .33, 9.27, z + 1.4, HALF)


def canvas_rack():
    """Hochregal für Leinwände: senkrechte Fächer, einige Keilrahmen darin."""
    b, w, d, hh = MeshBuilder(), 1.1, .60, 1.5
    for i in range(6):
        x = i * (w - .025) / 5
        b.box(x, -d, 0, x + .025, 0, hh, "kiefer")
    for z in (.05, .78, hh - .03):
        for i in range(5):
            x = i * (w - .025) / 5
            b.box(x + .025, -d, z, x + (w - .025) / 5, 0, z + .025, "kiefer")
    for i, (z, dd, t) in enumerate(((.075, .62, .5), (.075, .55, .62), (.805, .66, .48), (.805, .5, .55), (.075, .66, .58), (.805, .6, .4), (.805, .64, .5))):
        x = (i * 2 % 5) * (w - .025) / 5 + .06 + (i % 3) * .035
        b.box(x, -dd, z, x + .022, -.05, z + t, "leinwand")
    return b


def lab_bench():
    """Labortisch an der Ostwand der Dunkelkammer (Ursprung hinten links an der Wand, Länge in +y)."""
    b, L, d = MeshBuilder(), 3.3, .62
    b.box(-d, 0, .86, 0, L, .90, "edelstahl")
    b.box(-.015, 0, .90, 0, L, 1.35, "fliesen")
    for y in (.02, L / 2, L - .06):
        for x in (-d + .03, -.08):
            b.box(x, y, 0, x + .04, y + .04, .86, "schmiedeeisen")
    b.box(-d + .03, .02, .25, -.04, L - .02, .275, "kiefer")
    for z in (1.55, 1.95):
        b.box(-.26, .1, z, 0, L - .1, z + .028, "kiefer")
        for y in (.3, L / 2, L - .3):
            b.box(-.24, y, z - .02, 0, y + .02, z, "schmiedeeisen")
            b.box(-.015, y, z - .18, 0, y + .02, z, "schmiedeeisen")
    return b


def lines():
    """Zwei Leinen quer durch die Dunkelkammer (x-Richtung), Fotos hängt Godot auf."""
    b = MeshBuilder()
    for y in (0, .7):
        b.tube([(-1.65 + 3.63 * i / 12, y, 2.12 - .06 * 4 * (i / 12) * (1 - i / 12)) for i in range(13)], .003, "leinwand", 5)
    return b
