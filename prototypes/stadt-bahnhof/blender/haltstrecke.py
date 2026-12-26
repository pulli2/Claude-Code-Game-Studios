"""Bauteile der Bahnlinie, die Godot entlang der Strecke stapelt: Schwellen, Pfeiler, Stromschienenhalter, Zaun, Portal."""
from haltbau import *  # noqa: F401,F403
from gueterhof import prellbock, schwelle

NULL = at(0, 0, 0)


def kopf():
    """Hammerkopf quer zur Strecke, Oberkante z = 0 (Unterkante der Gleisträger), Breite 8,4 m."""
    q = Netz()
    wange(q, [(-4.2, 0), (4.2, 0), (4.2, -.45), (1.25, -1.55), (-1.25, -1.55), (-4.2, -.45)], -.85, .85, "halt_beton", .06)
    for y in (-2.95, -1.55, 1.55, 2.95):
        q.rbox((0, y, .04), (.5, .5, .08), "gummi_band", .01, 1)
    return q


def schaft():
    """1 m hohes Stück Pfeiler, Oberkante z = 0; wird in der Höhe gestreckt."""
    R = [(.95 * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .78, 1.05 * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)), 0) for a in np.linspace(0, TAU, 41)[:-1]]
    return Netz().loft([[(x, y, z) for x, y, _ in R] for z in (-1.0, 0)], "halt_beton", False, False)


def fuss():
    q = Netz()
    q.rbox((0, 0, .22), (2.3, 2.9, .56), "platz_granit", .06, 3)
    for e in (-1, 1):
        q.rbox((e * 1.156, 0, .30), (.012, 2.6, .14), "bahn_gelb", .003, 1)
    return q


def halter():
    """Halter und Isolator der Stromschiene; Gleisachse bei y = 0, Stromschiene bei y = 1,42."""
    q = Netz()
    q.rbox((0, 1.44, -.16), (.16, .26, .03), "mast_zink", .006, 1), q.rbox((0, 1.60, .02), (.05, .03, .36), "mast_zink", .006, 1), q.rbox((0, 1.52, .20), (.05, .18, .03), "mast_zink", .006, 1)
    q.revolve([(.035, .02), (.055, .04), (.035, .06), (.055, .08), (.035, .10), (.05, .115)], "zug_isolator", 12, "z", (0, 1.44, .07))
    return q


def zaun():
    """Stabgitterzaun, 2,5 m, 1,4 m hoch."""
    q = Netz()
    q.rbox((0, 0, .75), (.06, .06, 1.5), "halt_gruen", .006, 1), q.rbox((0, 0, 1.51), (.07, .07, .02), "halt_gruen", .004, 1)
    for z in (.12, .72, 1.36):
        q.rbox((1.25, 0, z), (2.5, .012, .03), "halt_gruen", .003, 1)
    for k in range(1, 25):
        q.rbox((k * .1, .008, .75), (.007, .007, 1.36), "halt_gruen", .001, 1)
    return q


def portal():
    """Tunnelportal für zwei Gleise: Bruchsteinwand mit Bogen, Gesims und Flügelmauern. Schiene z = 0, Blick nach -x."""
    q = Netz()
    A = bogen(0, 9.4, -.8, 3.0, 3.6, 32)
    extrude(q, [(-8.5, -.8), (8.5, -.8), (8.5, 8.2), (-8.5, 8.2)], -1.2, 0, "halt_bruchstein", None, .03, holes=[A])
    extrude(q, u_form(0, 9.4, -.8, 3.0, 3.6, .75, 32), -.05, .20, "granit", None, .05)
    q.rbox((0, .5, 8.32), (17.6, 2.0, .34), "granit", .05, 2)
    extrude(q, [(-.45, 5.6), (.45, 5.6), (.62, 7.1), (-.62, 7.1)], 0, .34, "granit", None, .04)
    for e in (-1, 1):
        extrude(q, [(0, -.8), (6.5, -.8), (6.5, 1.2), (0, 8.1)], -.45, .45, "halt_bruchstein", at(e * 8.6, 0, 0, -HALF + e * .35) , .05)
    T = at(0, 0, 0, -HALF)
    return Netz().add(q, T)


def kabeltrog():
    return Netz().rbox((.5, 0, .05), (.985, .40, .10), "sichtbeton", .012, 2)


def bruestung():
    """Lärmschutz am Gleisträger, 2 m: Pfosten, Glas, Handlauf."""
    q = Netz()
    q.rbox((0, 0, .48), (.05, .07, .96), "halt_stahl_hell", .006, 1)
    q.rbox((1.0, 0, .50), (1.94, .014, .78), "glas_klar", .003, 1)
    q.rbox((1.0, 0, .96), (2.0, .06, .04), "halt_stahl_hell", .008, 1), q.rbox((1.0, 0, .08), (2.0, .05, .05), "halt_stahl_hell", .008, 1)
    return q


def strecke(H):
    for n, f in (("schwelle", schwelle), ("prellbock", prellbock), ("kopf", kopf), ("schaft", schaft), ("fuss", fuss), ("halter", halter), ("zaun", zaun), ("portal", portal), ("trog", kabeltrog), ("bruestung", bruestung)):
        H.viel(n, f, NULL)
