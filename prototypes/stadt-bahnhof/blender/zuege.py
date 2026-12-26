"""Schienenfahrzeuge des Bahnhofs, eigene Entwürfe.

Aufruf: python zuege.py <zielordner> [name ...]  ->  zug_<name>.glb und zuege.json
Koordinaten: x rechts, y nach vorn, z nach oben; Ursprung auf Schienenoberkante in Fahrzeugmitte.
Bewegliche Teile sind eigene Objekte; ihre Bewegung steht in der JSON-Datei (teile) und in src/zug.gd (rad_, dg_, strom_).
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zugteile import *  # noqa: E402,F403


class Fahrzeug:
    """Sammelt feste Netze je Zone, bewegliche Teile und Angaben für die Physik."""

    def __init__(self, name, titel, L, **kw):
        self.name, self.B, self.fest = name, Baum("zug_" + name), {}
        self.A = dict(titel=titel, L=L, dg=[], achsen=[], teile=[], sitze=[], lampen=[], kasten=[], tueren=[], licht=[], **kw)
        self.vor = {}

    def z(self, zone):
        return self.fest.setdefault(zone, Netz())

    def teil(self, name, net, T, **kw):
        self.B.put(name, net, T, local=True)
        self.A["teile"].append(dict(n=name, **kw))

    def viel(self, name, net, T, parent=None):
        """Dasselbe Netz mehrfach als eigenes Objekt (teilt sich die Daten)."""
        if name not in self.vor:
            self.vor[name] = net().mesh(name)
        k = sum(1 for o in self.B.root.children_recursive if o.name.startswith(name + "__"))
        return self.B.put(f"{name}__{k}", self.vor[name], T, parent=parent)

    def gestell(self, y, dg, achsen, r, rad, i=None, dreh=0.0):
        """Drehgestell mit eigenen Radsätzen. dg: Netz, achsen: Lagen relativ zur Mitte."""
        i = len(self.A["dg"])
        o = self.B.put(f"dg_{i}", dg if not isinstance(dg, Netz) else dg.mesh(f"dg_{i}"), at(0, y, 0, dreh))
        for k, a in enumerate(achsen):
            self.B.put(f"rad_{i}_{k}", rad, np.array(o.matrix_world) @ at(0, a, r), parent=o)
        self.A["dg"].append(round(y, 3))
        self.A["achsen"].append([[round(a, 3) for a in achsen], r])

    def wand(self, x0, y0, z0, x1, y1, z1):
        self.A["kasten"].append([round(float(v), 3) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))])

    def sitz(self, x, y, z, dreh=0, art="gast"):
        """Sitzplatz: Augpunkt liegt in Godot über diesem Punkt."""
        self.A["sitze"].append([round(x, 3), round(y, 3), round(z, 3), round(dreh, 1), art])

    def lampe(self, x, y, z, e=.8, r=4.5):
        self.A["lampen"].append([round(x, 2), round(y, 2), round(z, 2), e, r])

    def scheinwerfer(self, p, e, art="weiss"):
        """art: weiss leuchtet in Fahrtrichtung, rot am Zugende."""
        self.A["licht"].append([*[round(float(v), 3) for v in p], e, art])

    def schirm(self, name, w, h, T):
        """Anzeige mit UV 0..1, Betrachter bei -y."""
        q = Netz()
        q.raw([(a * w / 2, 0, c * h / 2) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, -1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], "schirm")
        self.B.put("anz_" + name, q, T, local=True)

    def fertig(self, out):
        for k, b in self.fest.items():
            if b.V:
                self.B.put("fest_" + k, b)
        n = sum(len(o.data.polygons) for o in self.B.root.children_recursive if o.data)
        print(self.name, n, "Dreiecke", len(self.B.root.children_recursive), "Teile", len(self.A["sitze"]), "Sitze", flush=True)
        export([self.B.root], os.path.join(out, f"zug_{self.name}.glb"))
        json.dump(self.A, open(os.path.join(out, f"zug_{self.name}.json"), "w"), ensure_ascii=False, separators=(",", ":"))


def auf(K, e, x, z, d=0.0):
    """Punkt auf der Stirnfläche."""
    p, v = K.auf_stirn(e, [(x, z), (x, z + 1e-4)], 9)[0]
    P, N = surface(K.stirn(e), np.array([p]), np.array([v]), e < 0)
    return P[0] + N[0] * d


def spiegel(pts):
    return [(-x, z) for x, z in pts][::-1]


# ---- Führerstand ---------------------------------------------------------------------------------------------------------
def pult(F, y, z, w, e, tief=.62, name="a", h=.80):
    """Führerpult quer vor dem Fahrer, Blick in Richtung e. y = Vorderkante (zum Fahrer), z = Boden."""
    M = at(0, y, z, 0 if e > 0 else math.pi)
    b = Netz()
    P = [(0, 0), (0, h - .10), (-.10, h - .04), (-.10, h), (.24, h + .035), (.30, h + .22), (.36, h + .25), (tief, h + .25), (tief, 0)]
    wange(b, rounded(P, .02, 3), -w / 2, w / 2, "pult_grau", .01, glatt=30)
    b.rbox((0, .0, .32), (.62, .02, .56), "pult_dunkel", .006)            # Knieraum
    b.rbox((0, .06, .10), (.44, .20, .03), "zug_riffel", .008)
    nei = math.atan2(.185, .06)
    for i, (x, bw) in enumerate(((-.52, .30), (-.17, .32), (.18, .32), (.52, .30))):
        T = at(x, .268, h + .135, 0, -(HALF - nei))
        b.add(Netz().rbox((0, .01, 0), (bw, .03, .205), "pult_dunkel", .01), T)
        F.schirm(f"{name}_{i}", bw - .045, .165, M @ T @ at(0, -.008, 0))
    neig = math.atan2(.035, .34)
    tast = at(0, .07, h + .020, 0, neig)
    r = np.random.default_rng(3)
    for k in range(3):
        for i in range(26):
            x = -.70 + i * .056
            if abs(x + .30) < .10 or abs(x - .30) < .10:
                continue
            m = ["taste_weiss", "taste_weiss", "pult_dunkel", "taste_gelb", "taste_gruen", "taste_rot"][r.choice(6, p=[.35, .2, .2, .1, .1, .05])]
            b.add(Netz().rbox((x, -.10 + k * .055, .006), (.026, .026, .016), m, .004), tast)
    b.add(Netz().rbox((0, .10, .004), (.40, .10, .008), "papier", .002), tast)
    for x in (-w / 2 + .12, w / 2 - .12):                                  # Lüftungsdüsen, Mikrofon
        b.add(Netz().rbox((x, .12, .004), (.16, .05, .012), "zug_schwarz", .004), tast)
    b.tube([(w / 2 - .28, .10, h + .02), (w / 2 - .29, .08, h + .16), (w / 2 - .33, .02, h + .22)], .006, "zug_schwarz", 6)
    F.z("innen").add(b, M)
    for sg, n, m in ((-1, "fahr", "zug_schwarz"), (1, "brems", "taste_rot")):   # Hebel
        q = Netz()
        q.tube([(0, 0, 0), (0, 0, .10)], .009, "zug_chrom", 10)
        q.rbox((0, 0, .125), (.038, .038, .07), m, .016, 3)
        F.B.put(f"hebel_{n}_{name}", q, M @ at(sg * .30, .0, h + .01), local=True)
        b2 = Netz().rbox((sg * .30, .0, h + .014), (.07, .20, .02), "zug_schwarz", .006)
        F.z("innen").add(b2, M)
    F.z("innen").add(fuehrersitz(), M @ at(0, -.52, 0))
    p = M @ np.array([0, -.50, .52, 1.0])
    F.sitz(p[0], p[1], p[2], 0 if e > 0 else 180, "fahrer")


def fuehrerraum(F, K, e, y0, zf, yp, loch, sloch, n, w=2.44, tief=.95, lz=3.62, wand="zug_innen", geteilt=False, h=.80, bug=None):
    """Verkleideter Führerraum von der Rückwand y0 bis zur Stirn, Pult bei yp. geteilt: Durchgang zum Fahrgastraum."""
    i = F.z("innen")
    ye = e * (K.kante(e, np.array([zf + .1]))[0] + K.e[e]["t"] * .5)
    i.rbox((0, (y0 + ye) / 2, zf - .03), (2.72, abs(ye - y0), .06), "zug_boden_kabine", .004)
    F.wand(-1.42, y0, zf - .25, 1.42, ye, zf)
    yk = e * K.k[e][1]
    innenhaut(i, K, wand, .062, zf - .02, min(y0, yk), max(y0, yk), loch)
    innenstirn(i, K, e, bug or wand, .062, sloch, zf - .1)
    if not geteilt:
        i.flat(ring(K, y0, .062, zf - .02), wand, n=(0, e, 0))
        for x in (-.55, .55):                                           # Schaltschränke an der Rückwand
            i.rbox((x, y0 + e * .10, zf + .95), (.62, .20, 1.85), "zug_schale_hell", .015)
            i.rbox((x + .24, y0 + e * .205, zf + 1.0), (.02, .015, .14), "zug_chrom", .005)
            for k in range(3):
                i.rbox((x - .12 + k * .11, y0 + e * .204, zf + 1.62), (.07, .012, .05), ("taste_gruen", "taste_gelb", "pult_dunkel")[k], .004)
        feuerloescher(i, 0, y0 + e * .10, zf + .30)
        F.wand(-1.45, y0 - e * .1, zf, 1.45, y0 + e * .20, zf + 2.2)
    pult(F, yp, zf, w, e, tief, n, h)
    F.wand(-w / 2 - .08, yp - e * .03, zf, w / 2 + .08, yp + e * 1.4, zf + 1.0)
    i.rbox((0, e * (abs(y0) + .82), lz), (.9, .16, .03), "zug_lichtband", .008)
    F.lampe(0, e * (abs(y0) + .9), lz - .3, .6, 3.4)


# ---- Elektrolok ------------------------------------------------------------------------------------------------------------
def elok():
    """Vierachsige Schnellzuglok, 19,4 m."""
    F = Fahrzeug("elok", "Elektrolok BB 9041", 19.44, art="elektro", vmax=200, masse=86, kraft=300, leistung=6400)
    s = Schnitt([(0, 3.86), (1.02, 3.79, 2.2), (1.475, 3.36, .30), (1.475, 1.18, 0), (1.42, .96, .05), (0, .96)])
    end = dict(r=.34, dom=.09, cz=1.96, neig=[(.9, .10), (1.25, .0), (1.95, .02), (2.3, .16), (3.45, .86), (3.9, 1.22)])
    K = Kasten(s, -9.1, 9.1, end, end)
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    loch, reg, wins = [], [], []
    ym = K.k[1][1]
    reg += [(K.band(.9, 1.235), "lok_grau"), (K.band(3.42, 3.9), "lok_dach"), ([[(-ym, -s.v_z(3.42)), (ym, -s.v_z(3.42)), (ym, s.v_z(3.42)), (-ym, s.v_z(3.42))]], "lok_dach")]
    reg += [(K.band(1.62, 1.86), "lok_creme"), (K.band(1.52, 1.565), "lok_creme")]
    for e in (1, -1):
        for sd in (1, -1):
            reg.append(([K.seite_poly([(e * 6.98, 2.06), (e * ym, 2.06), (e * ym, 3.42), (e * 7.32, 3.42)], sd)], "zug_maske"))
            w = K.seite_poly([(e * 7.42, 2.22), (e * 8.02, 2.22), (e * 7.72, 3.08), (e * 7.42, 3.08)], sd, .07)
            loch.append(w)
            wins.append((K.S, w, True))
    maske = [(-1.6, 2.06), (1.6, 2.06), (1.6, 3.42), (-1.6, 3.42)]
    front = rounded([(-1.20, 2.28), (1.20, 2.28), (1.13, 3.32), (-1.13, 3.32)], .11, 5)
    band = [[(-1.6, 1.62), (1.6, 1.62), (1.6, 1.86), (.55, 1.86), (.0, 1.72), (-.55, 1.86), (-1.6, 1.86)], [(-1.6, 1.52), (1.6, 1.52), (1.6, 1.565), (-1.6, 1.565)]]
    sl, sr = [], []
    for e in (1, -1):
        w = K.auf_stirn(e, front)
        sl.append([w])
        wins.append((K.stirn(e), w, e < 0))
        lamp = [K.auf_stirn(e, rrect(x - .19, 1.29, x + .19, 1.47, .088, 6), .03) for x in (-1.0, 1.0)]
        sr.append([([K.auf_stirn(e, dense(maske, .1))], "zug_maske"), ([K.auf_stirn(e, dense([(-1.6, 3.42), (1.6, 3.42), (1.6, 3.95), (-1.6, 3.95)], .1))], "lok_dach"),
                   ([q for l in band for q in K.stirn_flaeche(e, l)], "lok_creme"), (K.stirn_flaeche(e, [(-1.6, .9), (1.6, .9), (1.6, 1.235), (-1.6, 1.235)]), "lok_grau"), (lamp, "zug_maske")])
    # Türen des Führerstands
    tuer = []
    for e in (1, -1):
        for sd in (1, -1):
            t = K.seite(e * 6.28 - .36, 1.28, e * 6.28 + .36, 3.26, .06, sd)
            loch.append(t)
            tuer.append((e, sd, t))
    K.haut(a, "lok_rot", loch, reg, stirn_loch=sl, stirn_reg=sr)
    for S, w, f in wins:
        scheibe(a, S, w, f, glas="glas_front", dick=.06)
    for e, sd, t in tuer:
        a.rim(K.S, t, 0, -.06, "zug_gummi", flip=True)
        q = Netz()
        g = grow(t, -.012)
        win = K.seite(e * 6.28 - .20, 2.18, e * 6.28 + .20, 3.02, .06, sd)
        lo, hi = np.min(g, 0) - .05, np.max(g, 0) + .05
        creme = [(l[:], "lok_creme") for l in (K.band(1.62, 1.86), K.band(1.52, 1.565))]
        q.skin(K.S, [lo[0], hi[0]], np.linspace(lo[1], hi[1], 14), "lok_rot", outline=[g], holes=[win], regions=creme, offset=-.004, flip=True, thick=.045, near=.004, hinten="zug_innen")
        q.rim(K.S, g, -.004, -.049, "zug_gummi", flip=True, out=True)
        scheibe(q, K.S, win, True, tief=.025, dick=.05)
        x = s.x_z(2.1) * sd
        q.rbox((x + sd * .012, e * 6.28 - e * .26, 2.08), (.018, .12, .035), "zug_chrom", .008)
        y0 = e * 6.28 + e * .36
        F.teil(f"tuer_{'v' if e > 0 else 'h'}{'r' if sd > 0 else 'l'}", Netz().add(q, at(-x, -y0, 0)), at(x, y0, 0), art="dreh", achse="z", grad=80 * e * sd, text="Führerstand öffnen", griff=[.10, .74, 2.0], griff_m=[0, -e * .37, 2.25])
        F.A["tueren"].append([e * 6.28, sd, 1.28, .72])
        for y in (-.44, .44):
            griff(a, (sd * s.x_z(1.3), e * 6.28 + y, 1.34), (sd * s.x_z(2.6), e * 6.28 + y, 2.66), (sd, 0, 0), ab=.06)
        trittstufen(u, sd * 1.50, e * 6.28, (1.0, .70, .40), sd, .46, .22)
    # Seitenwand: Lüftungsgitter, Klappen, Schrift
    for sd in (1, -1):
        for k in range(4):
            y = -4.2 + k * 2.8
            gitter(a, K.S, y - 1.15, 2.42, y + 1.15, 3.18, sd, True, 17, K)
        for y in (-2.8, 0.0, 2.8):
            a.rbox((sd * (s.x_z(2.8) - .004), y, 2.8), (.02, .16, .84), "lok_rot", .006)
        schrift(a, K, "GRANDE LIGNE", "BebasNeue", .40, "schrift_weiss", 0, 1.955 if False else 1.95, sd, .05)
        for e in (1, -1):
            schrift(a, K, "BB 9041", "BebasNeue", .20, "schrift_dunkel", e * 5.15, 1.67, sd, .015)
        for y in (-5.0, -2.5, 2.5, 5.0):                                # Wartungsklappen als feine Fugen
            l = K.seite(y - .42, 1.30, y + .42, 1.50, .03, sd)
            a.skin(K.S, [min(p[0] for p in l) - .02, max(p[0] for p in l) + .02], sorted([sd * s.v_z(1.52), sd * s.v_z(1.28)]), "zug_dunkel", outline=[l], holes=[grow(l, -.007)], offset=.0015, flip=True, near=0)
    for e in (1, -1):                                                     # Stirn: Lampen, Nummer, Griffe, Wischer
        for x in (-1.0, 1.0):
            for k, (dx, r, m) in enumerate(((-.085, .068, "weiss"), (.085, .068, "rot"))):
                p = auf(K, e, x + dx * (1 if x > 0 else -1), 1.38, .004)
                lampe_rund(a, p, r, e, "zug_licht" if m == "weiss" else "zug_licht_rot")
                F.scheinwerfer(p, e, m)
        p = auf(K, e, 0, 3.56, .0)
        a.add(Netz().rbox((0, -.10, 0), (.42, .30, .17), "lok_dach", .05, 3), at(*p, 0 if e > 0 else math.pi))
        lampe_rund(a, p + (0, e * .055, 0), .062, e)
        F.scheinwerfer(p + (0, e * .06, 0), e, "weiss")
        S = K.stirn(e)
        for x in (-.55, .55):
            wischer(a, S, auf(K, e, x, 2.20), auf(K, e, x * .62, 2.80), .75) if e > 0 else None
        for x in (-1.12, 1.12):
            p0, p1 = auf(K, e, x * .92, 1.93), auf(K, e, x * .45, 1.93)
            griff(a, p0, p1, (0, e, 0), .012, .06)
        T = at(*(auf(K, e, 0, 1.335, 0) + (0, e * .025, 0)), 0 if e < 0 else math.pi)
        a.add(Netz().rbox((0, .012, 0), (.66, .05, .22), "lok_grau", .012, 3), T)
        text(a, "BB 9041", "BebasNeue", .17, "schrift_weiss", T @ at(0, -.016, -.06), .0, "c", .012)
        u.rbox((0, e * 8.86, .84), (2.62, .20, .28), "lok_grau", .03, 3)
        for x in (-.875, .875):
            puffer(a, x, e * (9.1 - .045), 1.05, e)
        haken(a, e * 9.075, 1.03, e)
        P = [(-1.30, .72), (1.30, .72), (1.30, .30), (1.12, .16), (.40, .16), (.0, .20), (-.40, .16), (-1.12, .16), (-1.30, .30)]
        extrude(u, P, -.02, .02, "zug_schwarz", at(0, e * 9.02, 0, 0, -e * .20), .008)
        extrude(u, [(-1.22, .30), (1.22, .30), (1.22, .345), (-1.22, .345)], .02 if e < 0 else -.024, .024 if e < 0 else -.02, "zug_warngelb", at(0, e * 9.02, 0, 0, -e * .20), .0)
    # Führerstand innen
    zf = 1.28
    for e, n in ((1, "a"), (-1, "b")):
        fuehrerraum(F, K, e, e * 5.78, zf, e * 7.45, loch, sl[0 if e > 0 else 1], n)
    # Rahmen, Geräte unter dem Kasten
    F.wand(-1.48, -9.1, .9, -1.36, 9.1, 1.28), F.wand(1.36, -9.1, .9, 1.48, 9.1, 1.28)
    u.rbox((0, 0, .90), (2.5, 17.4, .16), "zug_unterflur", .02)
    kasten_unten(u, -1.9, 1.9, .28, .92, -1.30, 1.30, "zug_unterflur", 3)
    for sg in (-1, 1):
        kasten_unten(u, -1.9, 1.9, .30, .90, 0, sg * 1.34, "zug_unterflur", 3)
        behaelter(u, 2.15, 2.95, sg * .95, .62, .16)
        behaelter(u, -2.95, -2.15, sg * .95, .62, .16)
    rad = radsatz(.575, 0).mesh("rad")
    g = drehgestell(2.7, .575, True, .60, False).mesh("dg")
    for y in (5.0, -5.0):
        F.gestell(y, g, (-1.35, 1.35), .575, rad)
    dach_geraete(F, d, [(5.0, -1), (-5.0, 1)], 3.86)
    return F


def dach_geraete(F, d, strom, zd, laenge=(-3.2, 3.2), mat="lok_dach"):
    """Dachaufbauten: Laufstege, Hochspannungsleitung mit Isolatoren, Lüfterhauben, Hörner, Stromabnehmer [(y, Richtung)]."""
    y0, y1 = laenge
    for y in np.arange(y0 + .5, y1, 1.55):
        d.rbox((0, y, zd + .03), (1.35, 1.25, .16), mat, .05, 3)
        for k in range(9):
            d.rbox((0, y - .48 + k * .12, zd + .115), (1.1, .05, .018), "zug_gitter", .004)
        for x in (-.62, .62):
            bolts(d, [(x, y - .56, zd + .09), (x, y + .56, zd + .09)], (0, 0, 1), .014, "zug_schraube")
    for x in (-.85,):
        for y in np.arange(y0, y1 + .1, 1.6):
            isolator(d, x, y, zd - .04, .24)
        d.tube([(x, y0 - .4, zd + .215), (x, y1 + .4, zd + .215)], .016, "kupfer", 10)
    d.rbox((.86, 0, zd + .07), (.24, 1.1, .20), "zug_schwarz", .03)
    isolator(d, .86, .3, zd + .16, .26, .075, 6)
    for i, (y, e) in enumerate(strom):
        T = at(0, y, zd + .30, 0 if e > 0 else math.pi)
        g, uarm, oarm, w = stromabnehmer()
        d.add(g, T)
        F.B.put(f"strom_u_{i}", uarm, T, local=True)
        F.B.put(f"strom_o_{i}", oarm, T, local=True)
        F.B.put(f"strom_w_{i}", w, T, local=True)
        F.A.setdefault("strom", []).append([round(y, 3), zd + .30, e])


def modelle():
    sys.modules.setdefault("zuege", sys.modules[__name__])
    import importlib
    r = {"elok": elok}
    for n in ("zuege_reise", "zuege_dampf", "zuege_gueter"):
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")):
            r.update(importlib.import_module(n).MODELLE)
    return r


def main(out, names):
    os.makedirs(out, exist_ok=True)
    alle = modelle()
    for n in names or alle:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        alle[n]().fertig(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
