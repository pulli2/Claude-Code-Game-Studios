"""Bauwerke zum Straßenbaukasten: Balken- und Bogenbrücken, Widerlager, Pfeiler, Tröge, Leitplanken, Lärmschutz, Masten und Schilder."""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from strassenbau import Netz, lage, stufe, unit

BETON, STAHL, ZINK = "strassenbeton", "brueckenstahl", "verzinkt"


def uhr(p):
    """Profil im Uhrzeigersinn: so zeigen die Flächen nach außen."""
    a = sum(np.mean(q[0]) * np.mean(r[1]) - np.mean(r[0]) * np.mean(q[1]) for q, r in zip(p, p[1:] + p[:1]))
    return p[::-1] if a > 0 else p


def zug(net, achse, s, profil, mat, **k):
    net.zug(achse.ringe(s, uhr(profil)), mat, zu=True, deckel=k.pop("deckel", True), **k)


class Muster:
    """Wiederholte Bauteile: Vorlage im glb, Plätze in der JSON-Datei [x, y, z, Drehung, Neigung, Größe]."""

    def __init__(self):
        self.vorlagen, self.plaetze = {}, {}

    def vorlage(self, name):
        self.vorlagen[name] = Netz()
        return self.vorlagen[name]

    def setze(self, name, p, winkel=0.0, kipp=0.0, groesse=1.0):
        self.plaetze.setdefault(name, []).append([round(float(q), 4) for q in (*p, winkel, kipp, groesse)])

    def reihe(self, name, achse, s0, s1, off, schritt, dz=0.0, dreh=0.0, neigen=False, hoehe=None):
        """Stellt Teile in festem Abstand entlang der Achse auf; lokal zeigt x in Laufrichtung."""
        n = max(int(round((s1 - s0) / schritt)), 1)
        for i in range(n):
            s = s0 + (i + 0.5) * (s1 - s0) / n
            p = achse.bei(s, off, dz)
            if hoehe is not None:
                p[2] = hoehe(p[None, :2])[0] + dz
            k = math.atan2(float(achse.z(s + 1) - achse.z(s - 1)), 2.0) if neigen else 0.0
            self.setze(name, p, float(achse.winkel(s)) + dreh, k)


def vorlagen(m):
    """Alle Kleinteile. Lokal: x längs der Straße, y nach links, z nach oben."""
    # Pfosten der Leitplanke: gekantetes Sigma-Profil mit Abstandhalter und Schraube
    n = m.vorlage("plankenpfosten")
    for a, b in (((-.05, -.003, -.9), (.05, .003, .69)), ((-.05, -.003, -.9), (-.044, .035, .69)), ((.044, -.003, -.9), (.05, .035, .69))):
        n.kasten(a, b, ZINK)
    n.kasten((-.035, .0, .50), (.035, .12, .62), ZINK, .004)
    n.kasten((-.02, .118, .54), (.02, .135, .58), ZINK, .004)
    # Füllstabgeländer, Feld von 2 m
    n = m.vorlage("gelaender")
    n.kasten((-.98, -.025, 1.0), (.98, .025, 1.05), "gelaenderlack", .006)
    n.kasten((-.98, -.015, .10), (.98, .015, .13), "gelaenderlack", .004)
    n.kasten((-1.0, -.035, 0), (-.93, .035, 1.05), "gelaenderlack", .006)
    n.kasten((.98, -.025, 1.0), (1.02, .025, 1.05), "gelaenderlack")
    n.kasten((-1.06, -.09, 0), (-.87, .09, .015), "gelaenderlack", .003)
    for x in (-1.03, -.90):
        for y in (-.065, .065):
            n.rohr([(x, y, .015), (x, y, .035)], .011, ZINK, 6)
    for i in range(16):
        x = -.93 + .035 + (i + .5) * (1.9 - .0) / 16
        n.kasten((x - .006, -.006, .13), (x + .006, .006, 1.0), "gelaenderlack")
    # Leitpfosten: hohles Dreiecksprofil mit schräger Kappe, schwarzem Band und Reflektor
    n = m.vorlage("leitpfosten")
    umriss = Polygon([(-.06, -.05), (.06, -.05), (.045, .02), (.018, .05), (-.018, .05), (-.045, .02)]).buffer(.008, quad_segs=2)
    q = np.array(umriss.exterior.coords)[:-1]
    hoch = [(-.3, "leitweiss"), (.70, "leitweiss"), (.70, "leitschwarz"), (.92, "leitschwarz"), (.92, "leitweiss"), (1.0, "leitweiss")]
    for (z0, k), (z1, _) in zip(hoch[::2], hoch[1::2]):
        ring = np.stack([np.c_[q[::-1], np.full(len(q), z)] for z in (z0, z1)])
        if z1 > .99:
            ring[1, :, 2] += -.35 * (ring[1, :, 1] + .05)
        n.zug(ring, k, zu=True, glatt=True, deckel=False)
    kappe = np.c_[q, 1.0 - .35 * (q[:, 1] + .05)]
    n.vieleck(kappe, "leitweiss", (0, .33, .94))
    n.kasten((-.02, -.064, .73), (.02, -.056, .90), "reflektor", .002)
    # Notrufsäule
    n = m.vorlage("notruf")
    n.kasten((-.16, -.12, 0), (.16, .12, 1.45), "warnorange", .025)
    n.kasten((-.22, -.18, -.2), (.22, .18, .03), BETON, .02)
    n.kasten((-.115, -.128, 1.02), (.115, -.118, 1.32), "leitschwarz", .004)
    for i in range(5):
        n.kasten((-.08, -.133, 1.20 + i * .018), (.08, -.126, 1.208 + i * .018), ZINK)
    n.rohr([(0, -.14, 1.10), (0, -.12, 1.10)], .025, "leitrot", 16)
    n.kasten((-.18, -.14, 1.45), (.18, .14, 1.50), "warnorange", .02)
    n.kasten((-.13, -.10, 1.50), (.13, .10, 1.74), "blaufolie", .015)
    # Straßenablauf
    n = m.vorlage("ablauf")
    n.kasten((-.27, -.17, -.05), (.27, -.14, .006), "gusseisen", .003)
    n.kasten((-.27, .14, -.05), (.27, .17, .006), "gusseisen", .003)
    for x in (-.255, .255):
        n.kasten((x - .015, -.17, -.05), (x + .015, .17, .006), "gusseisen", .003)
    for i in range(11):
        n.kasten((-.225 + i * .0425, -.14, -.05), (-.20 + i * .0425, .14, .003), "gusseisen")
    n.kasten((-.26, -.16, -.055), (.26, .16, -.035), "schacht")
    # Wandleuchte in der Unterführung
    n = m.vorlage("tunnelleuchte")
    n.kasten((-.62, 0, -.09), (.62, .10, .09), ZINK, .02)
    n.kasten((-.58, .095, -.065), (.58, .115, .065), "leuchtflaeche", .008)
    for x in (-.45, .45):
        n.kasten((x - .03, -.06, -.05), (x + .03, .02, .05), ZINK, .004)
    # Lager auf den Pfeilern
    n = m.vorlage("lager")
    n.kasten((-.32, -.32, 0), (.32, .32, .12), BETON, .015)
    n.kasten((-.24, -.24, .12), (.24, .24, .15), ZINK)
    n.rohr([(0, 0, .15), (0, 0, .24)], .20, "gummi", 20)
    n.kasten((-.24, -.24, .24), (.24, .24, .28), ZINK)
    # Betonschutzwand: Dilatationsfuge und Reflektor
    n = m.vorlage("wandreflektor")
    n.kasten((-.05, -.03, 0), (.05, .03, .09), ZINK, .004)
    n.kasten((-.042, -.034, .012), (.042, .034, .08), "reflektor", .002)
    # Fahrbahnteiler-Kegel an der Ausfahrtsnase
    n = m.vorlage("nasenpoller")
    prof = [(.0, 0), (.42, 0), (.42, .12), (.36, .2), (.36, 1.0), (.30, 1.12), (.0, 1.16)]
    for i, ((r0, z0), (r1, z1)) in enumerate(zip(prof[:-1], prof[1:])):
        a = -np.linspace(0, 2 * np.pi, 33)[:-1]
        ring = np.stack([np.c_[np.cos(a) * max(r, 1e-3), np.sin(a) * max(r, 1e-3), np.full(32, z)] for r, z in ((r0, z0), (r1, z1))])
        n.zug(ring, "leitgruen" if i != 3 else "reflektor", zu=True, glatt=True)


W_PROFIL = [(.000, .435), (.010, .445), (.030, .465), (.078, .49), (.083, .515), (.078, .54), (.030, .570), (.024, .59), (.030, .61), (.078, .640), (.083, .665), (.078, .69), (.030, .715), (.010, .735), (.0, .745)]


def leitplanke(net, m, achse, s0, s1, off, seite, dz=0.0, hoehe=None, absenken=(True, True), schritt=2.0):
    """Stahlschutzplanke. seite = +1: die Welle zeigt nach links (zur Fahrbahn), -1 nach rechts. Enden laufen in den Boden."""
    s = achse.zwischen(s0, s1, 2.0)
    zug_ = lambda q: achse.bei(q, off)[:, 2] if hoehe is None else hoehe(achse.xy(q, off))
    z = zug_(s) + dz
    tief = np.zeros(len(s))
    if absenken[0]:
        tief = np.maximum(tief, 1 - stufe(0, 9, s - s0))
    if absenken[1]:
        tief = np.maximum(tief, 1 - stufe(0, 9, s1 - s))
    p = W_PROFIL + [(o - .004, q) for o, q in W_PROFIL[::-1]]
    p = p if seite > 0 else [(-o, q) for o, q in p][::-1]
    ringe = np.stack([np.c_[achse.xy(s, off + o + .12 * seite), z + q - tief * .72] for o, q in p], 1)
    net.zug(ringe, ZINK, zu=True, glatt=True)
    n = max(int(round((s1 - s0) / schritt)), 1)
    for i in range(n + 1):
        q = s0 + i * (s1 - s0) / n
        t = np.interp(q, s, tief)
        if t < .75:
            pp = achse.xy(q, off)
            m.setze("plankenpfosten", (pp[0], pp[1], np.interp(q, s, z) - t * .72), float(achse.winkel(q)) + (0 if seite > 0 else math.pi))


def schutzwand(net, achse, s0, s1, off, dz=0.0, hoehe=None):
    """Doppelseitige Betonschutzwand (Stufenprofil), alle 6 m eine Scheinfuge."""
    half = [(.32, -.15), (.32, .06), (.27, .085), (.255, .27), (.135, .33), (.105, .885), (.09, .90)]
    prof = half + [(-o, z) for o, z in half[::-1]]
    n = max(int(round((s1 - s0) / 6.0)), 1)
    for i in range(n):
        a, b = s0 + i * (s1 - s0) / n + .012, s0 + (i + 1) * (s1 - s0) / n - .012
        s = achse.zwischen(a, b)
        if hoehe is None:
            zug(net, achse, s, [(off + o, dz + z) for o, z in prof], BETON)
        else:
            zz = hoehe(achse.xy(s, off)) - achse.z(s)
            zug(net, achse, s, [(off + o, dz + z + zz) for o, z in prof], BETON)


def kappen(net, m, achse, s0, s1, a, b, gelaender=True, planke=True, breite=1.75, mat=BETON, gehweg=(0, 0)):
    """Randkappen einer Brücke mit Bordkante, Gesims, Geländer und Schutzplanke."""
    s = achse.zwischen(s0, s1)
    for rand, k in ((a, -1), (b, 1)):
        w = breite
        prof = [(rand + k * o, z) for o, z in ((0, -.16), (0, .09), (.03, .12), (w - .05, .16), (w, .11), (w, -.62), (w - .05, -.65), (w - .30, -.65), (w - .30, -.30))]
        zug(net, achse, s, prof, mat)
        if gelaender:
            m.reihe("gelaender", achse, s0, s1, rand + k * (w - .16), 2.0, .155, neigen=True)
        if planke:
            leitplanke(net, m, achse, s0, s1, rand + k * .62, -k, .02, absenken=(False, False))


def uebergang(net, achse, s, a, b):
    """Fahrbahnübergang aus Stahl am Brückenende."""
    st = np.array([s - .17, s + .17])
    for d0, d1, mat, z in ((-.17, -.03, ZINK, .006), (.03, .17, ZINK, .006), (-.03, .03, "gummi", .002)):
        zug(net, achse, np.array([s + d0, s + d1]), [(a, -.05), (a, z), (b, z), (b, -.05)], mat)
    return st


def balkenbruecke(net, m, achse, s0, s1, a, b, pfeiler, grund, hoehe=1.15, stege=2, stahl=False, pfeilerform="stuetzen", kappe=1.75, gelaender=True, planke=True):
    """Überbau mit Balken, Kappen, Pfeilern und Lagern. pfeiler: Stationen; grund(P): Geländehöhe am Pfeilerfuß."""
    s = achse.zwischen(s0, s1)
    aa, bb = a - kappe + .3, b + kappe - .3
    mitte, w = (a + b) / 2, bb - aa
    st = [aa + w * (i + .5) / stege for i in range(stege)]
    if stahl:
        zug(net, achse, s, [(aa, -.12), (bb, -.12), (bb, -.30)] + [(st[-1] + .6, -.42), (st[0] - .6, -.42)] + [(aa, -.30)], BETON)
        for o in st:  # geschweißte Kastenträger mit Voute an den Pfeilern, Steifen und Schraubstößen
            tiefe = lambda q: hoehe + .55 * np.max([np.exp(-((q - p) / 9.0) ** 2) for p in pfeiler] + [np.zeros_like(q)], axis=0)
            q = achse.zwischen(s0, s1, 2.5)
            t = tiefe(q)
            zug(net, achse, q, [(o - 1.15, -.42), (o + 1.15, -.42), (o + .95, -.42 - t), (o - .95, -.42 - t)], STAHL)
            zug(net, achse, q, [(o - 1.12, -.42 - t), (o + 1.12, -.42 - t), (o + 1.12, -.47 - t), (o - 1.12, -.47 - t)], STAHL)
            for r in np.arange(s0 + 3.5, s1 - 1, 3.5):
                tt = float(tiefe(np.array([r]))[0])
                for k in (-1, 1):
                    zug(net, achse, np.array([r - .012, r + .012]), [(o + k * 1.02, -.44), (o + k * 1.32, -.44), (o + k * 1.10, -.42 - tt), (o + k * .93, -.42 - tt)], STAHL)
        for r in np.linspace(s0 + 8, s1 - 8, max(int((s1 - s0) / 9), 2)):  # Querträger
            for o0, o1 in zip(st[:-1], st[1:]):
                zug(net, achse, np.array([r - .12, r + .12]), [(o0 + 1, -.55), (o1 - 1, -.55), (o1 - 1, -1.05), (o0 + 1, -1.05)], STAHL)
        unten = hoehe + .55 + .47
    else:
        sw = min(w / stege * .46, 2.2) / 2
        prof = [(aa, -.12), (bb, -.12), (bb, -.32)]
        for o in st[::-1]:
            prof += [(o + sw + .55, -.46), (o + sw, -hoehe + .03), (o + sw - .03, -hoehe), (o - sw + .03, -hoehe), (o - sw, -hoehe + .03), (o - sw - .55, -.46)]
        prof += [(aa, -.32)]
        zug(net, achse, s, prof, BETON, deckel=False)
        for r, k in ((s0, -1), (s1, 1)):
            zug(net, achse, np.array([r, r - k * .02]) if k > 0 else np.array([r, r + .02]), [(aa, -.12), (bb, -.12), (bb, -hoehe), (aa, -hoehe)], BETON)
        unten = hoehe
    kappen(net, m, achse, s0, s1, a, b, gelaender, planke, kappe)
    for p in pfeiler:
        x = achse.bei(p, mitte)
        wi = float(achse.winkel(p))
        kopf = x[2] - unten - .28
        fuss = min(grund(achse.xy(np.array([p] * 3), np.array([st[0], mitte, st[-1]])))) - 1.0
        L = st[-1] - st[0]
        M = lage((x[0], x[1], 0), wi)
        if pfeilerform == "stuetzen":
            for o in st:
                q = achse.bei(p, o)
                saeule(net, q[0], q[1], fuss, kopf - .7, .55)
            net.kasten((-.65, -L / 2 - 1.0, kopf - .75), (.65, L / 2 + 1.0, kopf), BETON, .06, M)
        else:  # Scheibe mit runden Enden, oben breiter
            wandpfeiler(net, M, L + 2.0, fuss, kopf)
        for o in st:
            q = achse.bei(p, o)
            m.setze("lager", (q[0], q[1], kopf), wi)
    for r in (s0, s1):
        uebergang(net, achse, r, a + .02, b - .02)
    return unten


def saeule(net, x, y, z0, z1, r, mat=BETON, n=28):
    a = -np.arange(n) * 2 * np.pi / n
    ring = np.stack([np.c_[x + np.cos(a) * r, y + np.sin(a) * r, np.full(n, z)] for z in np.linspace(z0, z1, 6)])
    net.zug(ring, mat, zu=True, glatt=True)
    b = np.stack([np.c_[x + np.cos(a) * q, y + np.sin(a) * q, np.full(n, z)] for q, z in ((r + .14, z0), (r + .14, z0 + 1.12), (r + .02, z0 + 1.2))])
    net.zug(b, mat, zu=True, glatt=False)


def wandpfeiler(net, M, breite, z0, z1, dick=.55):
    a = np.linspace(-np.pi / 2, np.pi / 2, 11)
    ringe = []
    for z, w, d in ((z0, breite * .80, dick), (z1 - 2.6, breite * .80, dick), (z1 - 1.3, breite * .88, dick * 1.04), (z1 - .35, breite, dick * 1.1), (z1, breite, dick * 1.1)):
        h = w / 2 - d
        q = np.r_[np.c_[np.cos(a) * 0 + np.sin(a) * d, h + np.cos(a) * d], np.c_[-np.sin(a) * d, -h - np.cos(a) * d]]
        ringe.append(np.c_[q, np.full(len(q), z)])
    t = Netz()
    R = np.stack(ringe)
    v = np.cross(R[1, 0] - R[0, 0], R[0, 1] - R[0, 0])
    if v @ np.r_[R[0, 0, :2], 0] < 0:
        R = R[:, ::-1]
    t.zug(R, BETON, zu=True, glatt=True)
    t.vieleck(R[-1], BETON, (0, 0, 1))
    net.nimm(t, M)


def widerlager(net, achse, s, k, a, b, unten, gelaende, kappe=1.75, fluegel=9.0, mat=BETON):
    """Widerlagerwand mit Auflagerbank und Flügeln. k = +1: das Bauwerk liegt in Laufrichtung davor, -1: dahinter."""
    aa, bb = a - kappe + .25, b + kappe - .25
    z = float(achse.z(s))
    tief = z - unten - .30
    # Bank und Wand
    t = np.sort(np.array([s + k * .75, s - k * .55]))
    zug(net, achse, t, [(aa, -unten - .30), (bb, -unten - .30), (bb, -unten - 4.6), (aa, -unten - 4.6)], mat)
    t = np.sort(np.array([s - k * .03, s - k * .55]))
    zug(net, achse, t, [(aa, -.14), (bb, -.14), (bb, -unten - .35), (aa, -unten - .35)], mat)
    # Flügel seitlich zurück, oben mit Gesims
    st = achse.zwischen(*sorted((s + k * .75, s - k * fluegel)), 1.5)
    for rand, r in ((a, -1), (b, 1)):
        o0, o1 = rand + r * (kappe - .75), rand + r * (kappe - .25)
        g = np.minimum(gelaende(achse.xy(st, rand + r * (kappe + .3))) - achse.z(st) - .9, -1.2)
        zug(net, achse, st, [(o0, -.30), (o1, -.30), (o1, g), (o0, g)], mat)
    return tief


def boeschungstreppe(net, m, oben, unten, breite=.8):
    """Betontreppe mit Geländer an der Böschung neben dem Widerlager. oben, unten: Punkte auf dem Gelände."""
    oben, unten = np.asarray(oben, float), np.asarray(unten, float)
    d = unten - oben
    lauf, fall = np.linalg.norm(d[:2]), -d[2]
    n = max(int(round(fall / .17)), 2)
    w = math.atan2(d[1], d[0])
    M = lage(oben, w)
    for i in range(n):
        net.kasten((i * lauf / n - .02, -breite / 2, -(i + 1) * fall / n - .5), ((i + 1) * lauf / n + .03, breite / 2, -i * fall / n - .02), BETON, .015, M)
    for y in (-breite / 2 - .07, breite / 2 + .07):
        net.kasten((-.1, y - .07, -.25), (.0, y + .07, .1), BETON, .01, M)
        wange = np.array([[(0, y - .07, -.5), (0, y - .07, .10), (0, y + .07, .10), (0, y + .07, -.5)], [(lauf, y - .07, -fall - .5), (lauf, y - .07, -fall + .10), (lauf, y + .07, -fall + .10), (lauf, y + .07, -fall - .5)]], float)
        t = Netz()
        t.zug(wange[:, ::-1], BETON, zu=True, deckel=True)
        net.nimm(t, M)
    y = breite / 2 + .07
    h = np.array([(x, y, -x / lauf * fall + .10 + .92) for x in np.linspace(0, lauf, 3)])
    t = Netz()
    t.rohr(np.r_[[(-.25, y, 1.02 - .1)], h, [(lauf + .2, y, -fall + .92)]], .024, ZINK, 10)
    for x in np.linspace(.05, lauf - .05, max(int(lauf / 1.6), 2)):
        t.rohr([(x, y, -x / lauf * fall), (x, y, -x / lauf * fall + 1.02)], .02, ZINK, 10)
    net.nimm(t, M)


def rahmendecke(net, m, achse, s0, s1, a, b, dick=.95, kappe=1.1):
    """Überbau eines Rahmens (Unterführung): Platte, Kappen mit Geländer und Leitplanke."""
    s = achse.zwischen(s0, s1)
    zug(net, achse, s, [(a - kappe + .2, -.12), (b + kappe - .2, -.12), (b + kappe - .2, -dick), (a - kappe + .2, -dick)], BETON)
    kappen(net, m, achse, s0, s1, a, b, True, True, kappe)


def trogwand(net, achse, s0, s1, off, seite, krone, fuss, dick=.45, mat=BETON, fuge=8.0):
    """Stützmauer neben einer tiefer liegenden Straße. seite: +1 links; krone(s), fuss(s): absolute Höhen. Mit Abdeckstein und Blockfugen."""
    n = max(int(round((s1 - s0) / fuge)), 1)
    for i in range(n):
        s = achse.zwischen(s0 + i * (s1 - s0) / n + .01, s0 + (i + 1) * (s1 - s0) / n - .01, 2.0)
        z = achse.z(s)
        kr, fu = krone(s) - z, fuss(s) - z
        zug(net, achse, s, [(off, fu), (off, kr), (off + seite * dick, kr), (off + seite * dick, fu)], mat)
        zug(net, achse, s, [(off - seite * .06, kr), (off - seite * .06, kr + .12), (off - seite * .03, kr + .15), (off + seite * (dick + .03), kr + .17), (off + seite * (dick + .06), kr + .14), (off + seite * (dick + .06), kr)], mat)


def laermschutz(net, achse, s0, s1, off, hoehe_boden, h=4.0, feld=4.0, glas=(), dz=0.0):
    """Lärmschutzwand: Stahlpfosten, Betonsockel, gelochte Aluminiumkassetten, in den Bereichen `glas` durchsichtige Scheiben."""
    n = max(int(round((s1 - s0) / feld)), 1)
    st = np.linspace(s0, s1, n + 1)
    P = achse.xy(st, off)
    z = hoehe_boden(P) + dz
    for i in range(n + 1):
        stirn = min(i, n - i)
        hh = h - max(0, 3 - stirn) * .5
        M = lage((*P[i], z[i]), float(achse.winkel(st[i])))
        for y0, y1, x in ((-.10, -.085, .10), (.085, .10, .10), (-.09, .09, .006)):
            net.kasten((-x, y0, -.8), (x, y1, hh + .06), ZINK, 0, M)
        if i == n:
            break
        w = math.atan2(P[i + 1, 1] - P[i, 1], P[i + 1, 0] - P[i, 0])
        L = np.linalg.norm(P[i + 1] - P[i])
        zf = min(z[i], z[i + 1])
        M = lage((*P[i], zf), w)
        net.kasten((.012, -.07, -.6), (L - .012, .07, .5), BETON, .01, M)
        hh = h - max(0, 2 - min(i, n - 1 - i)) * .5
        klar = any(a <= st[i] < b for a, b in glas)
        k = 0
        y = .5
        while y < hh - .01:
            if klar and y >= .99:
                net.kasten((.02, -.012, y + .02), (L - .02, .012, hh - .06), "schallglas", 0, M)
                for q in (y - .01, hh - .07):
                    net.kasten((.012, -.03, q), (L - .012, .03, q + .05), ZINK, .004, M)
                break
            net.kasten((.012, -.055, y + .008), (L - .012, .055, y + .492), ("laerm_gruen", "laerm_hell", "laerm_gruen", "laerm_gruen")[(i // 6 + k) % 4], .012, M)
            y += .5
            k += 1
        if not klar:
            net.kasten((0, -.075, hh), (L, .075, hh + .05), ZINK, .008, M)


def bogenbruecke(net, achse, s0, bogen, weite, pfeiler, a, b, kaempfer, stich, grund, bruest=1.0, mat="sandstein_quader", glatt="stein_werk"):
    """Gewölbte Steinbrücke: `bogen` Öffnungen von `weite` m, dazwischen Pfeiler mit Vorköpfen, Brüstung mit Abdecksteinen."""
    W = (b - a)
    s1 = s0 + bogen * weite + (bogen - 1) * pfeiler
    mitten = [s0 + weite / 2 + i * (weite + pfeiler) for i in range(bogen)]
    def leibung(s):  # Höhe der Gewölbeleibung, NaN über den Pfeilern
        z = np.full(np.shape(s), np.nan)
        for i, m in enumerate(mitten):
            r = ((weite / 2) ** 2 + stich[i] ** 2) / (2 * stich[i])
            d = np.abs(s - m)
            k = d <= weite / 2 + 1e-6
            z[k] = kaempfer + np.sqrt(np.maximum(r * r - np.minimum(d[k], weite / 2) ** 2, 0)) - (r - stich[i])
        return z
    ring = .62
    for rand, k in ((a, -1), (b, 1)):
        for i, m in enumerate(mitten):  # Stirnwand über jedem Bogen
            s = np.linspace(m - weite / 2 - pfeiler / 2, m + weite / 2 + pfeiler / 2, 61)
            s = np.sort(np.r_[s, m - weite / 2, m + weite / 2])
            zu = leibung(s)
            zu = np.where(np.isnan(zu), grund - 1.0, zu)
            for q0, q1, z0, z1 in zip(s[:-1], s[1:], zu[:-1], zu[1:]):
                if abs(z0 - z1) > 2.0:  # Kämpfer: der Streifen neben dem Bogen gehört ganz zum Pfeiler
                    z0 = z1 = min(z0, z1)
                p = [achse.xy(q0, rand), achse.xy(q1, rand)]
                t = achse.z(np.array([q0, q1])) + .10
                v = np.array([[*p[0], z0], [*p[1], z1], [*p[1], t[1]], [*p[0], t[0]]])
                f = [(0, 1, 2), (0, 2, 3)] if k < 0 else [(0, 2, 1), (0, 3, 2)]
                uv = np.array([[q0, -z0], [q1, -z1], [q1, -t[1]], [q0, -t[0]]])
                net.add(mat, v, f, np.tile([*(np.array([-achse.richtung(m)[1], achse.richtung(m)[0]]) * k), 0], (4, 1)), uv)
            # Bogensteine: einzelne Keilsteine, leicht vorstehend, Schlussstein größer
            r = ((weite / 2) ** 2 + stich[i] ** 2) / (2 * stich[i])
            zm = kaempfer - (r - stich[i])
            w = math.asin(weite / 2 / r)
            n = 2 * int(w * r / .42) + 1
            for j in range(n):
                w0, w1 = -w + 2 * w * j / n, -w + 2 * w * (j + 1) / n
                aus = ring + (.20 if j == n // 2 else (.06 if j % 2 else 0))
                f_ = .012
                q = [(m + math.sin(u) * (r + e), zm + math.cos(u) * (r + e)) for u, e in ((w0 + f_ / r, 0), (w1 - f_ / r, 0), (w1 - f_ / r, aus), (w0 + f_ / r, aus))]
                vor = .09 if j == n // 2 else .055
                vv = np.array([[*achse.xy(x, rand + k * o), z] for o in (-.55, vor - .02) for x, z in q])
                c = vv[4:].mean(0)
                vv = np.r_[vv, c + (vv[4:] - c) * .93 + np.array([-achse.richtung(m)[1] * k, achse.richtung(m)[0] * k, 0]) * .02]
                fl = [(4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
                fl = [q[::-1] for q in fl] if k > 0 else fl
                net.add(glatt, vv, [t for q in fl for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
        # Gurtgesims und Brüstung
        s = achse.zwischen(s0 - 7, s1 + 7)
        zug(net, achse, s, [(rand - k * .1, .02), (rand + k * .16, .02), (rand + k * .20, .07), (rand + k * .20, .16), (rand - k * .1, .20)], glatt)
        zug(net, achse, s, [(rand + k * .06, .12), (rand + k * .06, bruest), (rand - k * .34, bruest), (rand - k * .34, .02)], mat)
        nn = int((s1 - s0 + 14) / 1.1)
        for j in range(nn):
            q = np.array([s0 - 7 + j * (s1 - s0 + 14) / nn + .006, s0 - 7 + (j + 1) * (s1 - s0 + 14) / nn - .006])
            zug(net, achse, q, [(rand + k * .13, bruest), (rand + k * .13, bruest + .09), (rand + k * .09, bruest + .13), (rand - k * .37, bruest + .13), (rand - k * .41, bruest + .09), (rand - k * .41, bruest)], glatt)
    for i, m in enumerate(mitten):  # Gewölbe von unten
        s = np.linspace(m - weite / 2, m + weite / 2, 41)
        z = leibung(s)
        R = np.stack([np.c_[achse.xy(s, np.full(41, o)), z] for o in (a, (a + b) / 2, b)], 1)
        net.zug(R[:, ::1] if np.cross(R[21, 0] - R[20, 0], R[20, 1] - R[20, 0])[2] < 0 else R[:, ::-1], mat, glatt=True)
    for i in range(bogen - 1):  # Pfeiler mit spitzen Vorköpfen
        c = mitten[i] + weite / 2 + pfeiler / 2
        M = lage((*achse.xy(c, 0.0), 0), float(achse.winkel(c)))
        h = pfeiler / 2
        for z0, z1, e, stoff in ((grund - 1.5, kaempfer - .25, 0.0, mat), (kaempfer - .25, kaempfer, .10, glatt), (grund - 1.5, grund + .55, .28, glatt)):
            kopf = Polygon([(-h - e, a), (0, a - h * 1.5 - e), (h + e, a), (h + e, b), (0, b + h * 1.5 + e), (-h - e, b)])
            net.platte(kopf, z0, z1, stoff, M)
        for rand, k in ((a, -1), (b, 1)):  # Dach der Vorköpfe
            p = np.array([(-h - .1, rand, kaempfer), (0, rand + k * (h * 1.5 + .1), kaempfer), (h + .1, rand, kaempfer), (0, rand, kaempfer + 1.3)])
            f = [(0, 1, 3), (1, 2, 3)] if k < 0 else [(1, 0, 3), (2, 1, 3)]
            t = Netz()
            t.add(glatt, p, f)
            net.nimm(t, M)
    # Widerlager mit seitlichen Mauern
    for r, k in ((s0, -1), (s1, 1)):
        q = np.sort(np.array([r, r + k * 7.0]))
        for rand, l in ((a, -1), (b, 1)):
            zug(net, achse, q, [(rand, .10), (rand - l * .6, .02), (rand - l * .6, grund - 1.0 - float(achse.z(r))), (rand, grund - 1.0 - float(achse.z(r)))], mat)
        zug(net, achse, np.sort(np.array([r, r + k * .8])), [(a, -.6), (b, -.6), (b, grund - 1.0 - float(achse.z(r))), (a, grund - 1.0 - float(achse.z(r)))], mat)
    return s0 - 7, s1 + 7


# --- Schilder -------------------------------------------------------------------------------------------------
def tafel(net, name, w, h, M, ecke=.06, form=None, dick=.012, rahmen=True):
    """Schildertafel: Vorderseite (lokal -y) mit Bild `schild_<name>`, Rückseite verzinkt mit Aussteifung. M: Mitte der Tafel."""
    if form is None:
        form = box(-w / 2, -h / 2, w / 2, h / 2).buffer(-ecke).buffer(ecke, quad_segs=5)
    K = M @ np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1]])  # Bildebene x/z, Vorderseite -y
    t = Netz()
    t.platte(form, 0, dick, ZINK, np.eye(4))
    t.teile[ZINK] = [q for q in t.teile[ZINK] if not (q[1][:, 2] > .9).all()]  # vorn sitzt nur das Bild, sonst flimmert es aus der Ferne
    net.nimm(t, K)
    from strassenbau import dreiecke
    v, f = dreiecke(form)
    q = Netz()
    q.add("schild_" + name, np.c_[v, np.full(len(v), dick + .001)], f, np.tile([0, 0, 1.0], (len(v), 1)), np.c_[v[:, 0] / w + .5, .5 - v[:, 1] / h])
    net.nimm(q, K)
    if rahmen and w > 1.4:
        for z in np.linspace(-h * .32, h * .32, max(2, int(h / 1.1) + 1)):
            net.kasten((-w * .46, 0, z - .04), (w * .46, .05, z + .04), ZINK, .004, M)


def schild(net, x, y, z, winkel, tafeln, hoehe=2.2, mast=.038, mat=ZINK):
    """Schild am Rohrpfosten. winkel: Blickrichtung des Fahrers. tafeln: [(Name, w, h, Form)], von oben nach unten."""
    M = lage((x, y, z), winkel - math.pi / 2)
    oben = hoehe + sum(q[2] + .05 for q in tafeln)
    t = Netz()
    breit = max(q[1] for q in tafeln)
    xs = (0,) if breit < 1.3 else (-breit * .32, breit * .32)
    for xx in xs:
        t.rohr([(xx, .05, -.5), (xx, .05, oben + .04)], mast, mat, 14)
        t.kasten((xx - .14, -.09, -.3), (xx + .14, .19, .02), BETON, .015)
    net.nimm(t, M)
    zz = oben
    for n, w, h, form in tafeln:
        tafel(net, n, w, h, M @ lage((0, 0, zz - h / 2)), form=form)
        for xx in xs:
            for k in (-.25, .25):
                net.kasten((xx - .05, -.005, zz - h / 2 + k * h - .015), (xx + .05, .10, zz - h / 2 + k * h + .015), mat, .003, M)
        zz -= h + .05


def schilderbruecke(net, achse, s, o0, o1, winkel, tafeln, boden, hoehe=6.6):
    """Verkehrszeichenbrücke über eine Fahrtrichtung. tafeln: [(Name, Versatz, w, h)]."""
    P = [achse.bei(s, o) for o in (o0, o1)]
    zb = [float(boden(p[None, :2])[0]) for p in P]
    zz = float(achse.z(s)) + hoehe
    w = math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0])
    L = np.linalg.norm((P[1] - P[0])[:2])
    M = lage((P[0][0], P[0][1], 0), w)
    t = Netz()
    for x, z0 in ((0, zb[0]), (L, zb[1])):
        t.kasten((x - .21, -.21, z0 - .3), (x + .21, .21, zz + 1.5), ZINK, .03)
        t.kasten((x - .36, -.36, z0 - .1), (x + .36, .36, z0 + .04), ZINK, .01)
        t.kasten((x - .7, -.7, z0 - .8), (x + .7, .7, z0 - .02), BETON, .04)
        for i in (-1, 1):
            for j in (-1, 1):
                t.rohr([(x + i * .28, j * .28, z0 + .04), (x + i * .28, j * .28, z0 + .12)], .022, ZINK, 6)
    for z in (zz + .15, zz + 1.35):  # Fachwerkriegel
        for y in (-.35, .35):
            t.kasten((-.1, y - .07, z - .07), (L + .1, y + .07, z + .07), ZINK, .012)
    n = int(L / 1.3)
    for i in range(n):
        x0, x1 = i * L / n, (i + 1) * L / n
        for y in (-.35, .35):
            t.rohr([(x0, y, zz + (.15 if i % 2 else 1.35)), (x1, y, zz + (1.35 if i % 2 else .15))], .035, ZINK, 8)
        for z in (zz + .15, zz + 1.35):
            t.rohr([(x0, -.35, z), (x0, .35, z)], .03, ZINK, 8)
            t.rohr([(x0, -.35 if i % 2 else .35, z), (x1, .35 if i % 2 else -.35, z)], .022, ZINK, 8)
    t.kasten((0, .38, zz + .20), (L, .95, zz + .23), ZINK)  # Wartungssteg
    net.nimm(t, M)
    for name, o, b, h in tafeln:
        p = achse.bei(s, o)
        T = lage((p[0], p[1], zz + .75), winkel - math.pi / 2)
        T = T @ lage((0, -.55, 0))
        tafel(net, name, b, h, T, .12, dick=.03)
        for xx in (-b * .3, b * .3):
            net.kasten((xx - .04, .03, -h * .45), (xx + .04, .14, h * .45), ZINK, .004, T)
