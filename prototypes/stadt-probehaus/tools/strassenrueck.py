"""Rückseiten der Straßenhäuser: verputzte oder gemauerte Wand mit Fenstern, Hoftür, Balkonen, Regenrinne und Fallrohr.
Maße wie im Haus: Front bei y = 0, Rückwand bei y = TIEF, x von 0 bis W, z ab Gehweg."""
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union

from strassenbau import Netz

TIEF = 11.56
WAND = {"kino": "putz_grau", "baeckerei": "putz_ocker", "buch": "ziegel_rot", "wein": "putz_weiss", "blumen": "putz_d", "friseur": "putz_grau", "hotel": "ziegel_gelb", "gemuese": "putz_weiss",
        "schreiner": "ziegel_dunkel", "brasserie": "putz_d", "uhren": "putz", "apotheke": "putz_grau", "spielzeug": "ziegel_bunt"}
M = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)  # Wandebene (x, z) nach (x, y, z), Dicke nach vorn


def fenster(n, x, z, b, h, sprosse=True, rahmen="lack_weiss"):
    """Fenster in der Leibung: Blendrahmen, Mittelpfosten, Scheibe, Sohlbank."""
    y = TIEF - .13
    r = .07
    for a, c in (((x, z), (x + r, z + h)), ((x + b - r, z), (x + b, z + h)), ((x, z), (x + b, z + r)), ((x, z + h - r), (x + b, z + h))):
        n.kasten((a[0], y - .06, a[1]), (c[0], y, c[1]), rahmen)
    if b > 1.0:
        n.kasten((x + b / 2 - .045, y - .05, z + r), (x + b / 2 + .045, y + .012, z + h - r), rahmen)
    if sprosse:
        n.kasten((x + r, y - .045, z + h * .70), (x + b - r, y + .004, z + h * .70 + .05), rahmen)
    n.kasten((x + r, y - .035, z + r), (x + b - r, y - .025, z + h - r), "fensterglas")
    n.kasten((x - .06, TIEF - .13, z - .06), (x + b + .06, TIEF + .07, z), "stein_grau", .012)


def balkon(n, x, z, b=2.5, t=1.25):
    """Balkon mit Betonplatte und Stabgeländer."""
    n.kasten((x, TIEF - .05, z - .17), (x + b, TIEF + t, z - .02), "stein_grau", .012)
    e = "lack_anthrazit"
    y1 = TIEF + t - .05
    for a, c in (((x + .04, y1), (x + b - .04, y1)), ((x + .04, TIEF), (x + .04, y1)), ((x + b - .04, TIEF), (x + b - .04, y1))):
        lo, hi = np.minimum(a, c), np.maximum(a, c)
        for z0, z1 in ((.08, .11), (.98, 1.03)):
            n.kasten((lo[0] - .022, lo[1] - .022, z + z0), (hi[0] + .022, hi[1] + .022, z + z1), e)
        k = max(1, round(float(np.linalg.norm(hi - lo)) / .125))
        for i in range(k + 1):
            p = lo + (hi - lo) * i / k
            n.kasten((p[0] - .008, p[1] - .008, z + .10), (p[0] + .008, p[1] + .008, z + .99), e)
    for s in (x + .25, x + b - .25):  # Konsolen
        n.kasten((s - .05, TIEF - .05, z - .34), (s + .05, TIEF + t * .7, z - .17), "stein_grau", .01)


def rueckseite(name, W, F, top):
    """Netz einer Rückwand. F sind die Fußbodenhöhen, top die Traufe."""
    n = Netz()
    r = np.random.default_rng(sum(map(ord, name)))
    k = max(2, int(W // 2.6))
    mitte = (np.arange(k) + .5) * (W - .9) / k + .45
    treppe = k // 2 if k > 2 else 99       # Achse des Treppenhauses: Fenster auf halber Höhe
    mit_balkon = {k - 1} if W < 10 else {0, k - 1}
    loch = []
    for e, z in enumerate(F):
        hoch = (F + [top])[e + 1] - z
        for i, x in enumerate(mitte):
            if i == treppe:
                if e + 1 < len(F):
                    b, h, z0 = .95, 1.25, z + hoch - .55
                    if e == 0:
                        loch.append((x - .5, .02, 1.0, 2.15, "tuer"))
                        z0 = max(z0, 2.75)
                else:
                    continue
            elif e and i in mit_balkon:
                b, h, z0 = 1.5, min(2.25, hoch - .45), z + .06
                loch.append((x - b / 2, z0, b, h, "balkon"))
                continue
            else:
                b, h, z0 = (1.25, min(1.45, hoch - 1.25), z + .92) if e else (1.35, 1.35, 1.05)
            loch.append((x - b / 2, z0, b, h, "fenster"))
    wand = box(.02, -.3, W - .02, top + .05).difference(unary_union([box(x, z, x + b, z + h) for x, z, b, h, _ in loch]))
    # Dicke zeigt nach -y: Außenfläche bei TIEF
    A = M.copy()
    A[1, 3] = TIEF
    n.platte(wand, 0.0, .28, WAND[name], A)
    n.kasten((.02, TIEF, -.3), (W - .02, TIEF + .03, .55), "stein_grau")
    for x, z, b, h, art in loch:
        if art == "tuer":
            n.kasten((x, TIEF - .16, z), (x + b, TIEF - .10, z + h), "lack_petrol", .01)
            n.kasten((x + .16, TIEF - .11, z + 1.2), (x + b - .16, TIEF - .092, z + h - .2), "fensterglas")
            n.kasten((x + b - .12, TIEF - .10, z + 1.0), (x + b - .09, TIEF - .04, z + 1.14), "edelstahl")
            n.kasten((x - .15, TIEF - .1, -.3), (x + b + .15, TIEF + .35, .02), "stein_grau", .01)
        else:
            fenster(n, x, z, b, h, sprosse=art == "fenster" and r.random() < .8)
        if art == "balkon":
            balkon(n, x + b / 2 - 1.25, z, 2.5, 1.2)
    # Räume hinter den Fenstern der Straßenseite: Zwischenwand, Seitenwände und Decken
    n.kasten((.12, 2.62, 0), (W - .12, 2.70, top), "wand_laden")
    for x in (.34, W - .40):
        n.kasten((x, .45, 0), (x + .06, 2.62, top), "wand_laden")
    for z in F[1:] + [top]:
        n.kasten((.34, .45, z - .28), (W - .34, 2.62, z - .02), "decke")
    n.rohr([(x, TIEF + .36, top - .02) for x in np.linspace(0, W, 3)], .075, "zink", 10, False)  # Regenrinne
    x = .22
    n.rohr([(x, TIEF + .36, top - .05), (x, TIEF + .30, top - .25), (x, TIEF + .09, top - .55), (x, TIEF + .09, .35), (x, TIEF + .09, -.2)], .05, "zink", 10)
    for z in np.arange(1.5, top - 1, 2.4):
        n.kasten((x - .07, TIEF, z), (x + .07, TIEF + .15, z + .04), "zink")
    return n


def eckbau(a, nachbarn, nr):
    """Schmaler Eckbau mit abgeschrägter Ecke zwischen zwei Häuserzeilen. Die Ecke liegt im Ursprung, der Bau reicht nach +x und +y bis a.
    nachbarn: Einträge [{F, top, ...}] der beiden Häuser daneben; das höhere gibt Stockwerke und Traufe vor."""
    n = Netz()
    hoch = max(nachbarn, key=lambda d: d["top"])
    F, top = hoch["F"], hoch["top"] + .55
    wand = ("sandstein", "putz_d", "stein_hell", "putz_ocker", "ziegel_gelb")[nr % 5]
    f, b, d = 2.0, a + .12, .3       # Abschrägung, Kantenlänge (greift hinter die Nachbarn), Wanddicke
    ecken = [(f, 0), (0, f), (0, b), (b, b), (b, 0)]
    for i in range(5):
        p, q = np.array(ecken[i], float), np.array(ecken[(i + 1) % 5], float)
        L = float(np.linalg.norm(q - p))
        t = (q - p) / L
        # Wandebene: x längs, y Höhe, Dicke nach innen; außen liegt links von t, weil die Ecken im Uhrzeigersinn laufen
        aussen = np.array([-t[1], t[0]])
        if np.dot(aussen, (p + q) / 2 - np.array([b, b]) / 2) < 0:
            aussen = -aussen
        A = np.eye(4)
        A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3] = (*t, 0), (0, 0, 1), (*-aussen, 0), (*p, 0)
        links = np.linalg.det(A[:3, :3]) < 0
        if links:                    # Rechtssystem behalten: von der anderen Seite her aufziehen
            A[:3, 0], A[:3, 3] = (*-t, 0), (*q, 0)
        umriss = box(0, -.4, L, top)
        loch = []
        if i == 0:
            for e, z in enumerate(F):
                h = (F + [hoch["top"]])[e + 1] - z
                loch.append((L / 2 - .62, .02, 1.24, min(2.75, h - .7), "tuer") if e == 0 else (L / 2 - .62, z + .75, 1.24, min(1.9, h - 1.25), "fenster"))
            umriss = umriss.difference(unary_union([box(x, z, x + w, z + h) for x, z, w, h, _ in loch]))
        n.platte(umriss, 0, d, wand, A)
        g = Netz()                   # Zierteile in Wandkoordinaten: x längs, y Höhe, z nach innen
        if i in (0, 1, 4):
            g.kasten((-.02, -.4, -.05), (L + .02, .62, .1), "granit", .015)
            g.kasten((-.05, F[1] - .22, -.12), (L + .05, F[1] + .02, .1), "stein_hell", .03)
            g.kasten((-.12, top - .30, -.30), (L + .12, top, .1), "stein_hell", .05)
            g.kasten((-.06, top - .52, -.14), (L + .06, top - .30, .1), "stein_hell", .03)
        for x, z, w, h, art in loch:
            for u, v in (((x - .16, z), (x, z + h + .16)), ((x + w, z), (x + w + .16, z + h + .16)), ((x, z + h), (x + w, z + h + .16))):
                g.kasten((*u, -.05), (*v, .06), "stein_hell", .012)
            r = .075
            holz = "eiche_dunkel" if art == "tuer" else "lack_weiss"
            for u, v in (((x, z), (x + r, z + h)), ((x + w - r, z), (x + w, z + h)), ((x, z + h - r), (x + w, z + h)), ((x, z), (x + w, z + r))):
                g.kasten((*u, .14), (*v, .21), holz, .008)
            if art == "tuer":
                for k in (0, 1):     # zweiflügelig, oben verglast, darüber ein Oberlicht
                    x0, x1 = x + r + k * (w / 2 - r), x + w / 2 + k * (w / 2 - r)
                    g.kasten((x0 + .005, z + r, .16), (x1 - .005, z + 1.0, .20), holz, .01)
                    g.kasten((x0 + .09, z + .22, .145), (x1 - .09, z + .86, .165), holz, .012)
                    for u, v in (((x0 + .005, z + 1.0), (x0 + .10, z + 2.12)), ((x1 - .10, z + 1.0), (x1 - .005, z + 2.12)), ((x0 + .005, z + 2.02), (x1 - .005, z + 2.12))):
                        g.kasten((*u, .16), (*v, .20), holz, .008)
                g.kasten((x, z + 2.12, .14), (x + w, z + 2.20, .21), holz, .01)
                g.kasten((x + w / 2 + .03, z + .95, .10), (x + w / 2 + .06, z + 1.25, .13), "messing", .008)
                g.kasten((x + r, z + 1.0, .175), (x + w - r, z + h - r, .185), "fensterglas")
                g.kasten((x - .2, -.4, -.32), (x + w + .2, .02, .3), "granit", .012)
            else:
                g.kasten((x + w / 2 - .045, z + r, .13), (x + w / 2 + .045, z + h - r, .20), holz, .008)
                g.kasten((x + r, z + h * .68, .14), (x + w - r, z + h * .68 + .055, .20), holz, .008)
                g.kasten((x + r, z + r, .175), (x + w - r, z + h - r, .185), "fensterglas")
                g.kasten((x - .20, z - .13, -.14), (x + w + .20, z, .1), "stein_hell", .02)
        n.nimm(g, A)
    # Zeltdach aus Schiefer mit Knauf
    m = np.array([b, b]) * .56
    s = (*m, top + 2.6)
    rand = [np.array(e, float) + (np.array(e, float) - m) * .10 for e in ecken]
    for i in range(5):
        p, q = rand[i], rand[(i + 1) % 5]
        nn = np.cross(np.array([*(q - p), 0]), np.array([s[0] - p[0], s[1] - p[1], 2.6]))
        if nn[2] < 0:
            nn = -nn
        n.vieleck([(*p, top), (*q, top), s], "schiefer_grau", nn)
    n.vieleck([(*r, top) for r in rand], "zink", (0, 0, -1))
    n.rohr([(*m, top + 2.45), (*m, top + 2.75), (*m, top + 3.3)], .07, "kupfer", 10, True, .015)
    return n
