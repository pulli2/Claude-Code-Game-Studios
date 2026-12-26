"""Rechnet das Streckennetz der kleinen Bahnhöfe aus Knotenpunkten und schreibt src/bahnlinie.json.

python3 tools/bahnlinie_plan.py <hoehen.raw> <strassenverlauf.json> [bild.png]
hoehen.raw: float32, Welt x 2000..3100 und z -1700..1700 im Raster 10 m (tools/bahnlinie_hoehen.gd).

Jede Linie besteht aus Teilen (nach einem Sprung im Tunnel beginnt ein neues), jedes Teil aus Knoten in Fahrtrichtung:
(x, z, Bogenradius, Schienenhöhe, Versatz nach rechts). Gefahren wird rechts. Linien, die sich ein Gleis teilen,
haben dort dieselben Knoten, daraus werden dieselben Blöcke."""
import json
import math
import sys

import numpy as np

SCHRITT = 4.0                                                            # Abstand der Stützpunkte
HOCH = 6.47                                                              # Schienenhöhe der Hochbahn, Bahnsteig 7,23
AUF = .35                                                                # Schiene auf ebenem Boden
HBF = -.76
A, B = 2.25, 5.65                                                        # Versatz auf der Strecke, am Bahnsteig
C34, C12 = 1058.7, 1040.9                                                # Gleispaare 3/4 und 1/2 des Hauptbahnhofs
N, S = -909.0, 893.0                                                     # Querlinien im Westen (z klein) und Osten der Stadt
XS, XK = -145.0, 385.0                                                   # Strand, Stadtkern
WEST, OST = (665.0, N), (665.0, S)

STATIONEN = {                                                            # Mitte x, z, Richtung des Bahnsteigs (Grad), Bauart, Kennfarbe, Höhe des Bahnsteigs
    "hbf": dict(titel="Hauptbahnhof", p=(1010, 0, 22), dreh=-90, art="hbf", akzent="halt_akzent"),
    "weststadt": dict(titel="Weststadt", p=(*WEST,), dreh=0, art="stadt", akzent="halt_akzent_gelb"),
    "oststadt": dict(titel="Oststadt", p=(*OST,), dreh=0, art="stadt", akzent="halt_akzent_gruen"),
    "altstadt": dict(titel="Altstadt", p=(XK, -489), dreh=90, art="stadt", akzent="halt_akzent_rot"),
    "stadtmitte": dict(titel="Stadtmitte", p=(XK, 53), dreh=90, art="stadt", akzent="halt_akzent_blau"),
    "schulviertel": dict(titel="Schulviertel", p=(XK, 593), dreh=90, art="stadt", akzent="halt_akzent_violett"),
    "strand_west": dict(titel="Strand West", p=(XS, -309), dreh=90, art="strand", akzent="halt_akzent"),
    "strand_ost": dict(titel="Strand Ost", p=(XS, 353), dreh=90, art="strand", akzent="halt_akzent_koralle"),
    "flug_strand": dict(titel="Flughafen Strand", p=(150, 1850), dreh=90, art="flughafen", akzent="halt_akzent_blau"),
    "flug_berg": dict(titel="Flughafen Berg", p=(1660, -1355), dreh=90, art="flughafen", akzent="halt_akzent_violett"),
    "berg": dict(titel="Bergstation", p=(2698, -745), dreh=-90, art="berg", akzent="halt_akzent_rot"),
}


def K(x, z, r=0.0, y=HOCH, o=A):
    return (float(x), float(z), float(r), float(y), float(o))


def um(p, d, e, y=HOCH, bis=(-135, -45, 45, 135)):
    """Knoten rund um eine Station: d Fahrtrichtung, Gleise weichen dem Bahnsteig aus."""
    return [K(p[0] + d[0] * k, p[1] + d[1] * k, 0, y, B if abs(k) < 100 else A) for k in bis]


def zurueck(l):
    """Gegenrichtung derselben Strecke."""
    return l[::-1]


HBF_N = [K(C34, 22, 0, HBF), K(C34, -88, 0, HBF), K(C34, -338), K(C34, -700)]
HBF_S = [K(C34, 700 - 14), K(C34, 382), K(C34, 132, 0, HBF)]
BOGEN_W, BOGEN_O = [K(C34, N, 200)], [K(C34, S, 200)]
AN_W = um(WEST, (-1, 0), 0)                                              # 800, 710, 620, 530
AN_O = um(OST, (1, 0), 0)                                                # 530, 620, 710, 800
STADTKERN = [K(XK, N, 120)] + um((XK, -489), (0, 1), 0) + um((XK, 53), (0, 1), 0) + um((XK, 593), (0, 1), 0) + [K(XK, S, 120)]
KUESTE = [K(310, N), K(XS, N, 300)] + um((XS, -309), (0, 1), 0) + um((XS, 353), (0, 1), 0) + [K(XS, S, 300), K(310, S)]
# Hauptbahnhof (nach z klein) – Weststadt – … – Oststadt – Hauptbahnhof
RING = HBF_N + BOGEN_W + AN_W + KUESTE + AN_O + BOGEN_O + HBF_S
KERN = HBF_N + BOGEN_W + AN_W + STADTKERN + AN_O + BOGEN_O + HBF_S


def kopfende(l, seite):
    """Letztes Stück vor einem Kopfbahnhof: seite +1 hält rechts, -1 wechselt vorher das Gleis. Knoten: Weiche vorn, hinten, Bahnsteig, Ende."""
    w0, w1, p0, p1 = l
    return [w0, (*w1[:4], seite * A), (*p0[:4], seite * B), (*p1[:4], seite * B)]


FS = [K(150, 1610), K(150, 1690), K(150, 1800), K(150, 1890)]
FB = [K(1660, -1100, 0, AUF + .6), K(1660, -1180, 0, 3.0), K(1660, -1305), K(1660, -1395)]
ZU_FS = [K(310, S), K(150, S, 150)]
ZU_FB = [K(C34, -943, 240), K(1310, -943), K(1525, -943, 0, AUF), K(1660, -943, 130, AUF)]


def gegen(l):
    """Dieselben Knoten rückwärts; der Versatz bleibt rechts der Fahrtrichtung."""
    return [(x, z, r, y, o) for x, z, r, y, o in l[::-1]]


def express(seite):
    hin = gegen(kopfende(FS, -seite))                                    # Abfahrt am Strand
    hin += gegen(ZU_FS) + AN_O + BOGEN_O + HBF_S + HBF_N + ZU_FB + kopfende(FB, seite)
    her = gegen(kopfende(FB, -seite)) + gegen(ZU_FB) + gegen(HBF_N) + gegen(HBF_S) + gegen(BOGEN_O) + gegen(AN_O) + ZU_FS + kopfende(FS, seite)
    return [hin, her]


# Bergbahn: Hauptbahnhof – Trog und Tunnel – Bergstation – Tal – Tunnel – Hauptbahnhof
XB = 2698.0
STADT_A = [K(1580, 544, 0, -9), K(1480, 544, 0, -9), K(1246, 544, 0, AUF), K(C12, 544, 200, AUF), K(C12, 244, 0, AUF), K(C12, 132, 0, HBF),
           K(C12, -88, 0, HBF), K(C12, -200, 0, AUF), K(C12, -500, 200, AUF), K(1246, -500, 0, AUF), K(1480, -500, 0, -9), K(1580, -500, 0, -9)]
BERG = [K(2742, -1194, 0, 53.4), K(2742, -1074, 0, 53.8), K(2742, -1010, 220, 56.6), K(XB, -880, 220, 61.3)] + um((XB, -745), (0, 1), 0, 61.3, (-90, -40, 45)) + [
    K(XB, -610, 250, 61.3), K(2655, -430, 350, 57), K(2600, -60, 260, 45.5), K(2590, 330, 260, 31.5), K(2700, 620, 260, 22.0), K(2700, 880, 0, 14.5), K(2700, 1010, 0, 12.5), K(2700, 1110, 0, 12.5)]

LINIEN = {
    "ring_a": dict(titel="Küstenring", nr="S 1", teile=[RING], halte=["hbf", "weststadt", "strand_west", "strand_ost", "oststadt"], zuege=2),
    "ring_b": dict(titel="Küstenring", nr="S 1", teile=[gegen(RING)], halte=["hbf", "oststadt", "strand_ost", "strand_west", "weststadt"], zuege=2),
    "kern_a": dict(titel="Stadtlinie", nr="S 2", teile=[KERN], halte=["hbf", "weststadt", "altstadt", "stadtmitte", "schulviertel", "oststadt"], zuege=1),
    "kern_b": dict(titel="Stadtlinie", nr="S 2", teile=[gegen(KERN)], halte=["hbf", "oststadt", "schulviertel", "stadtmitte", "altstadt", "weststadt"], zuege=1),
    "flug_a": dict(titel="Flughafenzug", nr="FEX", teile=express(1), wende=True, halte=["flug_strand", "oststadt", "hbf", "flug_berg", "hbf", "oststadt"], zuege=1),
    "flug_b": dict(titel="Flughafenzug", nr="FEX", teile=express(-1), wende=True, halte=["flug_berg", "hbf", "oststadt", "flug_strand", "oststadt", "hbf"], zuege=1, start=1),
    "berg_a": dict(titel="Bergbahn", nr="B 1", teile=[STADT_A, BERG], halte=["hbf", "berg"], zuege=1),
    "berg_b": dict(titel="Bergbahn", nr="B 1", teile=[gegen(STADT_A), gegen(BERG)], halte=["hbf", "berg"], zuege=1),
}


# --- Geometrie ----------------------------------------------------------------------------------------------------------------
def rampe(u, l):
    """Höhenverlauf 0..1 über die Länge l mit ausgerundeten Enden."""
    r = min(45.0, l * .35)
    x = u * l
    m = 1 / (l - r)
    if x < r:
        return m * x * x / (2 * r)
    if x > l - r:
        return 1 - m * (l - x) ** 2 / (2 * r)
    return m * (x - r / 2)


def bahn(kn, geschlossen, weich=False):
    """Knoten -> Stücke [(Schlüssel, Punkte)] der versetzten Gleisachse. Punkte: x, y, z je SCHRITT, Endpunkte doppelt."""
    n = len(kn)
    ein, aus = [], []                                                    # Bogenanfang und -ende je Knoten (gleich bei r = 0)
    boegen = []
    for i, k in enumerate(kn):
        p = np.array(k[:2])
        if k[2] == 0 or (not geschlossen and i in (0, n - 1)):
            ein.append(p), aus.append(p), boegen.append(None)
            continue
        a, b = np.array(kn[i - 1][:2]), np.array(kn[(i + 1) % n][:2])
        u, v = (p - a) / np.linalg.norm(p - a), (b - p) / np.linalg.norm(b - p)
        w = math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)                 # + dreht nach rechts (z zeigt nach unten auf der Karte)
        t = k[2] * math.tan(abs(w) / 2)
        ein.append(p - u * t), aus.append(p + v * t)
        boegen.append((w, k[2], u))
    stuecke = []
    for i in range(n if geschlossen else n - 1):
        j = (i + 1) % n
        if boegen[i]:
            w, r, u = boegen[i]
            l = abs(w) * r
            m = max(2, round(l / SCHRITT) + 1)
            q = []
            rechts = np.array([-u[1], u[0]]) * math.copysign(1, w)
            for a in np.linspace(0, abs(w), m):
                q.append(ein[i] + rechts * r * (1 - math.cos(a)) + u * r * math.sin(a))
            stuecke.append((q, i, i))
        a, b = aus[i], ein[j]
        d = b - a
        l = np.linalg.norm(d)
        g = np.array(kn[j][:2]) - np.array(kn[i][:2])
        if l < .01:
            continue
        assert d @ g > 0, ("Bogen passt nicht", kn[i], kn[j])
        m = max(2, round(l / SCHRITT) + 1)
        stuecke.append(([a + d * u for u in np.linspace(0, 1, m)], i, j))
    # Höhe und Versatz laufen über den Weg von Knoten zu Knoten (Bogenmitte = Knoten)
    out = []
    weg = 0.0
    ort = {}                                                             # Knoten -> Weg
    pos = []
    for q, i, j in stuecke:
        l = sum(np.linalg.norm(q[k + 1] - q[k]) for k in range(len(q) - 1))
        if i == j:
            ort[i] = weg + l / 2
        else:
            ort.setdefault(i, weg)
            ort.setdefault(j, weg + l) if boegen[j] is None and j > i else None
        pos.append((weg, l))
        weg += l
    kw = [ort[i] for i in range(n)] + ([weg] if geschlossen else [])
    ky = [k[3] for k in kn] + ([kn[0][3]] if geschlossen else [])
    ko = [k[4] for k in kn] + ([kn[0][4]] if geschlossen else [])

    def wert(s, w, art):
        i = min(max(int(np.searchsorted(kw, s, "right")) - 1, 0), len(kw) - 2)
        l = kw[i + 1] - kw[i]
        u = min(max((s - kw[i]) / l, 0), 1)
        if w[i] == w[i + 1]:
            return w[i]
        return w[i] + (w[i + 1] - w[i]) * (rampe(u, l) if art else u * u * (3 - 2 * u))
    alle = []
    for (q, i, j), (w0, l) in zip(stuecke, pos):
        P = []
        for k, p in enumerate(q):
            s = w0 + l * k / (len(q) - 1)
            a, b = q[max(0, k - 1)], q[min(len(q) - 1, k + 1)]
            if boegen[i] and i == j:
                w, r, u = boegen[i]
                an = w * k / (len(q) - 1)
                d = np.array([u[0] * math.cos(an) - u[1] * math.sin(an), u[0] * math.sin(an) + u[1] * math.cos(an)])
            else:
                d = (b - a) / np.linalg.norm(b - a)
            o = wert(s, ko, 0)
            P.append([p[0] - d[1] * o, wert(s, ky, 1), p[1] + d[0] * o])
        alle.append(np.array(P))
    return alle


def glatt(teil):
    """Bergstrecke: Höhen über alle Stücke weich ziehen, damit an den Knoten kein Knick bleibt."""
    P = np.concatenate([q if i == 0 else q[1:] for i, q in enumerate(teil)])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, [0, 2]], axis=0), axis=1))])
    return P, s


GITTER_X = [65.0 + 80 * i for i in range(-3, 19)]                        # Querstraßen des Stadtrasters (laufen entlang z)
GITTER_Z = [-(39.0 + 60 * i) for i in range(-1, 25)] + [83.0 + 60 * i for i in range(0, 24)]


def strassennah(x, z, strassen, ueber):
    """Freier Abstand zur nächsten Fahrbahnkante; ueber: die Straße unter der Strecke selbst zählt nicht."""
    d = 99.0
    if math.hypot(x - 330, z) < 1200:
        for q in GITTER_X:
            if not (ueber and abs(q - ueber) < 1):
                d = min(d, abs(x - q) - 5.0)
        for q in GITTER_Z:
            d = min(d, abs(z - q) - 5.0)
    for n, a in strassen["achsen"].items():
        halb = 13.0 if n == "autobahn" else 7.0
        P = a["punkte"]
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            l = (x1 - x0) ** 2 + (z1 - z0) ** 2
            u = min(max(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / l, 0), 1)
            d = min(d, math.hypot(x - x0 - u * (x1 - x0), z - z0 - u * (z1 - z0)) - halb)
    return d


def bauwerke(bloecke, linien, nah, boden, strassen):
    """Bauform je Stützpunkt (h Hochbahn, r Rampe mit Mauern, b Boden, w Trog mit Wänden, t Tunnel), Pfeiler, Portale, Löcher im Stadtboden."""
    g, m = [], []
    for q in bloecke:
        g.append([boden(p[0], p[2]) for p in q])
        art = ""
        for p, h in zip(q, g[-1]):
            rel = p[1] - h
            berg = p[0] > 2200
            if berg:
                art += "t" if p[2] < -1030 or p[2] > 925 else "h" if rel > 4.2 else "b"
            elif p[1] < .2 and 1246 < p[0] < 1600:
                art += "t" if p[0] > 1396 else "w"
            else:
                art += "h" if rel > 2.8 else "r" if rel > .62 else "b"
        m.append(art)
    pfeiler, portale = [], []
    fertig = np.zeros((0, 2))
    alle = np.concatenate(bloecke)
    for name in ("ring_a", "kern_a", "flug_a", "flug_b", "berg_a"):
        for teil in linien[name]["teile"]:
            P = np.concatenate([bloecke[b][:-1] for b in teil])
            G = np.concatenate([g[b][:-1] for b in teil])
            M = "".join(m[b][:-1] for b in teil)
            N_ = np.concatenate([nah[b][:-1] for b in teil])
            i = 2
            while i < len(P) - 2:
                if M[i] != "h":
                    i += 1
                    continue
                t = (P[i + 1] - P[i - 1])[[0, 2]]
                t /= np.linalg.norm(t)
                links = np.array([t[1], -t[0]])
                d = N_[i][0]
                d = d if d < 11.5 else 0.0
                c = P[i][[0, 2]] + links * d / 2
                st = min(max(abs(c[0] - s["p"][0]), abs(c[1] - s["p"][-1])) for k, s in STATIONEN.items() if k != "hbf")
                if st < 25:                                              # die Station trägt ihre Gleise selbst
                    i += 1
                    continue
                strasse = 0
                if abs(c[0] - XS) < 1.5 and abs(t[1]) > .99:
                    strasse = -145.0
                elif abs(c[0] - XK) < 1.5 and abs(t[1]) > .99:
                    strasse = XK
                elif abs(c[0] - 150) < 8:                                # die Rasterstraße bei x 145 entfällt neben der Flughafenlinie
                    strasse = 145.0
                eng = strasse in (XS, XK) and not (strasse == XK and abs(c[1]) < 560)
                w = d + 5.2
                fuesse = [0.0] if w < 10.5 and not eng else [-max(w / 2 - 1.3, 5.6 if eng else 0), max(w / 2 - 1.3, 5.6 if eng else 0)]
                frei = min(strassennah(*(c + links * f), strassen, strasse) for f in fuesse)
                gleis = np.concatenate([[99.0], *[np.hypot(*(alle[abs(alle[:, 1] - P[i][1]) > 3][:, [0, 2]] - (c + links * f)).T) for f in fuesse]]).min()
                nachbar = np.hypot(*(fertig - c).T).min() if len(fertig) else 99.0
                if frei < 1.2 or gleis < 3.6 or nachbar < 11:
                    i += 1
                    continue
                breite = max(w, 2 * abs(fuesse[0]) + 1.8) if len(fuesse) > 1 else w
                pfeiler.append([round(float(v), 2) for v in (c[0], c[1], P[i][1], min(G[i], G[i]), math.degrees(math.atan2(-t[1], t[0])), breite)] + [[round(f, 2) for f in fuesse], [round(boden(*(c + links * f)), 2) for f in fuesse]])
                fertig = np.vstack([fertig, c])
                i += 5
            for i in range(1, len(M)):
                if (M[i] == "t") != (M[i - 1] == "t") and name == "berg_a":
                    k, e = (i, 1) if M[i] == "t" else (i - 1, -1)
                    t = (P[min(k + 1, len(P) - 1)] - P[k - 1])[[0, 2]]
                    t /= np.linalg.norm(t)
                    c = P[k][[0, 2]] + np.array([t[1], -t[0]]) * N_[k][0] / 2
                    portale.append([round(float(v), 3) for v in (c[0], P[k][1], c[1], t[0] * e, t[1] * e)])
    print(len(pfeiler), "Pfeiler,", len(portale), "Portale", portale)
    hoch = [bloecke[i] for i in range(len(bloecke)) if "h" in m[i]]
    # längste Spannweiten ohne Pfeiler
    weit = []
    for q in hoch:
        for p in q[::3]:
            d = np.hypot(*(fertig - p[[0, 2]]).T).min()
            st = min(max(abs(p[0] - s["p"][0]), abs(p[2] - s["p"][-1])) for k, s in STATIONEN.items() if k != "hbf")
            if d > 17 and st > 30:
                weit.append((round(float(d)), round(float(p[0])), round(float(p[2]))))
    print("weit weg vom nächsten Pfeiler:", sorted(weit)[::-1][:24])
    loecher = [[1028.0, -196.0, 1090.0, 240.0], [1246.0, -504.95, 1396.6, -495.05], [1246.0, 539.05, 1396.6, 548.95]]
    return dict(g=g, m=m, pfeiler=pfeiler, portale=portale, loecher=loecher)


def gelaende(bloecke, bau, boden):
    """Höhen des Berggeländes neben der Bahn: Planum 5 m beiderseits, Böschung 1:1,4, vor den Portalen senkrecht."""
    aus = {}
    P = np.concatenate([np.array([[*p, "tb h".index(a) if a in "tbh" else 9] for p, a in zip(q, m)]) for q, m in zip(bloecke, bau["m"]) if q[0][0] > 2200])
    P = P[P[:, 3] == 1]
    lo, hi = P.min(0), P.max(0)
    for x in np.arange(math.floor(lo[0] / 2) * 2 - 30, hi[0] + 30, 2):
        for z in np.arange(math.floor(lo[2] / 2) * 2 - 4, hi[2] + 4, 2):
            d = np.hypot(P[:, 0] - x, P[:, 2] - z)
            i = int(d.argmin())
            if d[i] > 26:
                continue
            soll, ist = P[i][1] - .62, boden(x, z)
            rand = max(0.0, d[i] - 4.2) / 1.4
            if d[i] < 4.2:
                h = soll
            elif ist > soll:
                h = min(ist, soll + rand)
            else:
                h = max(ist, soll - rand)
            if abs(h - ist) > .02:
                aus[(x, z)] = h
    print(len(aus), "Geländepunkte")
    return np.array([[x, h, z] for (x, z), h in aus.items()])


def main():
    H = np.fromfile(sys.argv[1], "f4").reshape(341, 111)
    strassen = json.load(open(sys.argv[2]))

    def boden(x, z):
        if x < 2200:
            return -.15
        i, j = (x - 2000) / 10, (z + 1700) / 10
        if not (0 <= i < 110 and 0 <= j < 340):
            return 0.0
        a, b = int(i), int(j)
        u, v = i - a, j - b
        return float((H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v)

    bloecke, index, linien = [], {}, {}
    for name, l in LINIEN.items():
        geschlossen = len(l["teile"]) == 1
        teile = []
        for t in l["teile"]:
            st = bahn(t, geschlossen)
            if name.startswith("berg") and t[0][0] > 2500:
                # gleichmäßiges Gefälle: Knotenhöhen als stetige Kurve statt einzelner Rampen
                P, s = glatt(st)
                ks, kh = [], []
                for k in t:
                    d = np.hypot(P[:, 0] - k[0], P[:, 2] - k[1])
                    ks.append(s[int(d.argmin())]), kh.append(k[3])
                o = np.argsort(ks)
                ks, kh = np.array(ks)[o], np.array(kh)[o]
                m = np.zeros(len(ks))                                    # monotone Kubik (Fritsch-Carlson)
                dl = np.diff(kh) / np.diff(ks)
                for i in range(1, len(ks) - 1):
                    if dl[i - 1] * dl[i] > 0:
                        w1, w2 = 2 * (ks[i + 1] - ks[i]) + ks[i] - ks[i - 1], ks[i + 1] - ks[i] + 2 * (ks[i] - ks[i - 1])
                        m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
                weg = 0.0
                for q in st:
                    for k in range(len(q)):
                        if k:
                            weg += math.hypot(q[k][0] - q[k - 1][0], q[k][2] - q[k - 1][2])
                        i = min(max(int(np.searchsorted(ks, weg, "right")) - 1, 0), len(ks) - 2)
                        h = ks[i + 1] - ks[i]
                        u = min(max((weg - ks[i]) / h, 0), 1)
                        q[k][1] = (2 * u ** 3 - 3 * u * u + 1) * kh[i] + (u ** 3 - 2 * u * u + u) * h * m[i] + (-2 * u ** 3 + 3 * u * u) * kh[i + 1] + (u ** 3 - u * u) * h * m[i + 1]
            ids = []
            for q in st:
                teiler = max(1, math.ceil((len(q) - 1) / 30))            # Blöcke höchstens 120 m
                g = np.linspace(0, len(q) - 1, teiler + 1).round().astype(int)
                for a, b in zip(g[:-1], g[1:]):
                    p = q[a:b + 1]
                    key = tuple(np.round([*p[0], *p[-1], *p[len(p) // 2]], 1))
                    if key not in index:
                        index[key] = len(bloecke)
                        bloecke.append(np.array(p))
                    ids.append(index[key])
            teile.append(ids)
        linien[name] = dict(titel=l["titel"], nr=l["nr"], teile=teile, wende=l.get("wende", False), rund=geschlossen, halte=l["halte"], zuege=l["zuege"], start=l.get("start", 0))
    # Konflikte: Blöcke, deren Achsen sich auf weniger als 3,6 m nahe kommen, ohne aufeinander zu folgen
    folge = set()
    for l in linien.values():
        for ids in l["teile"]:
            for a, b in zip(ids, ids[1:] + (ids[:1] if l["rund"] else [])):
                folge |= {(a, b), (b, a)}
    kasten = [(q.min(0) - 4, q.max(0) + 4) for q in bloecke]
    konflikt = [[] for _ in bloecke]
    nah = [np.full((len(q), 2), 99.0) for q in bloecke]                  # freier Abstand zum Nachbargleis links und rechts
    for i, p in enumerate(bloecke):
        for j, q in enumerate(bloecke):
            if i == j or (kasten[i][0] - 14 > kasten[j][1]).any() or (kasten[j][0] - 14 > kasten[i][1]).any():
                continue
            d = p[:, None, :] - q[None, :, :]
            hor = np.hypot(d[..., 0], d[..., 2])
            hoch = abs(d[..., 1])
            if (i, j) not in folge and ((hor < 3.6) & (hoch < 4)).any():
                konflikt[i].append(j)
            for k in range(len(p)):
                a, b = p[max(0, k - 1)], p[min(len(p) - 1, k + 1)]
                t = (b - a)[[0, 2]] / np.linalg.norm((b - a)[[0, 2]])
                for m in range(len(q) - 1):                              # Schnitt der Querachse mit dem Nachbargleis
                    u0, u1 = (q[m] - p[k])[[0, 2]], (q[m + 1] - p[k])[[0, 2]]
                    l0, l1 = u0 @ t, u1 @ t
                    if l0 * l1 > 0 or abs(l0 - l1) < 1e-6 or abs(q[m][1] - p[k][1]) > 3:
                        continue
                    f = l0 / (l0 - l1)
                    w = u0 + (u1 - u0) * f
                    s = w[1] * t[0] - w[0] * t[1]                        # + rechts der Fahrtrichtung
                    if abs(s) > .15:
                        nah[i][k][int(s > 0)] = min(nah[i][k][int(s > 0)], abs(s))
    # Auskunft
    for n, l in linien.items():
        L = sum(np.linalg.norm(np.diff(bloecke[b], axis=0), axis=1).sum() for t in l["teile"] for b in t)
        g = max(abs(np.diff(bloecke[b][:, 1]) / np.maximum(np.hypot(np.diff(bloecke[b][:, 0]), np.diff(bloecke[b][:, 2])), .1)).max() for t in l["teile"] for b in t)
        for t in l["teile"]:
            for a, b in zip(t, t[1:]):
                if np.linalg.norm(bloecke[a][-1] - bloecke[b][0]) > .01:
                    print("Lücke", n, bloecke[a][-1], bloecke[b][0])
        luecke = max(np.linalg.norm(bloecke[a][-1] - bloecke[b][0]) for t in l["teile"] for a, b in zip(t, t[1:]))
        print(n, f"{L:.0f} m, {sum(map(len, l['teile']))} Blöcke, steilste Stelle {g * 100:.1f} %, größte Lücke {luecke:.3f}")
    print(len(bloecke), "Blöcke,", sum(map(len, bloecke)), "Punkte,", sum(bool(k) for k in konflikt), "mit Konflikt")
    bau = bauwerke(bloecke, linien, nah, boden, strassen)
    json.dump(dict(stationen=STATIONEN, linien=linien, bau={k: v for k, v in bau.items() if k not in ("g", "m")},
                   bloecke=[dict(p=[[round(float(v), 3) for v in p] for p in q], k=k, n=[[round(float(v), 2) for v in p] for p in w], g=[round(v, 2) for v in g], m=m)
                            for q, k, w, g, m in zip(bloecke, konflikt, nah, bau["g"], bau["m"])]),
              open("src/bahnlinie.json", "w"), separators=(",", ":"), ensure_ascii=False)
    if len(sys.argv) > 4:                                                # Gelände der Berge: x, Höhe, z je Rasterpunkt
        gelaende(bloecke, bau, boden).astype("f4").tofile(sys.argv[4])
    if len(sys.argv) > 3:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(13, 15))
        xs, zs = 2000 + 10 * np.arange(111), -1700 + 10 * np.arange(341)
        ax.contour(xs, zs, H, levels=[0, 10, 20, 30, 40, 50, 60, 70, 80, 100, 150], colors="gray", linewidths=.4)
        for a in strassen["achsen"].values():
            p = np.array(a["punkte"])
            ax.plot(p[:, 0], p[:, 1], color="orange", lw=1)
        for q, k in zip(bloecke, konflikt):
            ax.plot(q[:, 0], q[:, 2], "r-" if k else "b-", lw=1)
        for n, s in STATIONEN.items():
            ax.plot(s["p"][0], s["p"][-1], "ks"), ax.text(s["p"][0] + 20, s["p"][-1], s["titel"])
        ax.set_aspect("equal"), ax.set_ylim(2000, -1500), ax.set_xlim(-300, 2950)
        plt.savefig(sys.argv[3], dpi=75, bbox_inches="tight")


main()
