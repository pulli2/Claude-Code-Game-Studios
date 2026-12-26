"""Blaulichtbalken für die Stadtautos und die Löschfahrzeuge. Aufruf: python blaufahrzeuge.py <ausgabeordner>. Front nach -y, Unterkante z = 0."""
from blaukern import *  # noqa: F401,F403


def balken_blaulicht(w, d=.27, h=.115, fuss=.06):
    """Flacher Dachbalken: blaue Hauben außen, dunkles Mittelteil mit Lautsprecher. Liefert (Körper, Blitz)."""
    q, bl = Netz(), Netz()
    P = lambda k, s: [(x, y) for x, y in rrect(-w / 2 + s, -d / 2 + s, w / 2 - s, d / 2 - s, .09, 6)]
    q.loft([[(x, y, z) for x, y in P(0, s)] for s, z in ((.03, fuss), (.004, fuss + .012), (0, fuss + .03), (.004, fuss + .034))], "geraet_schwarz")
    m = w * .17
    for e in (-1, 1):
        a, c = sorted((e * m, e * (w / 2 - .006)))
        r = [min(.085, .085)] * 4
        ring = lambda s, z: [(x, y, z) for x, y in rrect(a + s, -d / 2 + .006 + s, c - s, d / 2 - .006 - s, .075 - s * .5, 6)]
        q.loft([ring(s, z) for s, z in ((0, fuss + .034), (.002, fuss + h * .75), (.012, fuss + h * .95), (.035, fuss + h))], "blaulicht_glas")
        for k in range(3):                                       # Leuchtkörper hinter der Haube
            x = a + (k + .5) * (c - a) / 3
            for y in (-1, 1):
                q.rbox((x, y * (d / 2 - .03), fuss + .07), ((c - a) / 3.6, .02, .035), "alu_hell", .004, 1)
        bl.loft([[(x * 1.0, y, z) for x, y, z in ring(s - .003, z)] for s, z in ((.003, fuss + .037), (.004, fuss + h * .76), (.013, fuss + h * .97), (.036, fuss + h + .003))], "blitz_blau")
    q.rbox((0, 0, fuss + .034 + (h - .05) / 2), (2 * m - .01, d - .02, h - .05), "geraet_schwarz", .015, 2)
    for k in range(7):
        q.rbox((0, -d / 2 + .008, fuss + .045 + k * .008), (2 * m - .08, .006, .003), "gestell_grau", .001, 1)
    for e in (-1, 1):
        q.rbox((e * w * .33, 0, fuss / 2), (.05, d * .6, fuss + .02), "geraet_schwarz", .01, 1)
    return q, bl


if __name__ == "__main__":
    H = Bau("blaufahrzeuge")
    for n, w in (("balken_pkw", 1.12), ("balken_bus", 1.45)):
        q, bl = balken_blaulicht(w)
        H.B.put(n, q), H.B.put(n + "_blitz", bl)
    from loeschfahrzeuge import dlk, hlf
    for n, f in (("hlf", hlf), ("hlf_offen", lambda: hlf(True)), ("dlk", dlk)):
        q, bl = f()
        H.B.put(n, q), H.B.put(n + "_blitz", bl)
        print(n, q.tris() if callable(getattr(q, "tris", None)) else "")
    H.fertig(sys.argv[1], "blaufahrzeuge")
