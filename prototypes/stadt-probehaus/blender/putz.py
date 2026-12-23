"""Alternder Fassadenputz: Putzhaut mit echten Bruchstellen und die einmalige Alterungsmaske je Haus.

Ablauf (strasse.py): plan() legt aus Öffnungen, Sohlbänken und Gesimsen fest, wo Putz fehlt, geflickt oder gerissen ist;
haut() baut daraus die Wandfläche mit gebrochenen Löchern; maske() malt dieselbe Lage in <name>.png und <name>_risse.png.
Koordinaten: x an der Fassade, z hoch, Meter; Tiefe y ins Haus. Alles hängt nur am Hausnamen (Seed).

<name>.png        R Schmutz (Läufer, Ruß), G Verwitterung (0,5 neutral, hell ausgewaschen, dunkel satt),
                  B Abstand zum Schadensrand 0..8 cm, A Flicken
<name>_risse.png  RG Vektor zum nächsten Riss (+-25 mm; linear, daher auch zwischen Bildpunkten exakt), B Abstand 0..40 mm, A Breite 0..6 mm
"""
import math
import os
import random
import zlib

import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

PX, PX_R = 200, 100                                           # Bildpunkte je Meter: Maske, Rissfeld
UNTER, KERN = .010, .026                                      # Tiefe von Unterputz und Ziegel
R_VEK, R_ABST, R_BREIT, R_RAND = .025, .040, .006, .08        # Wertebereiche, siehe fassade.gdshader


# ---- Rauschen und Kleingeometrie ----------------------------------------------------------------------
def rausch(x, z, seed):
    """Wertrauschen 0..1 auf Feldern."""
    t = np.random.default_rng(seed & 0xffff).random((256, 256), dtype=np.float32)
    x, z = np.asarray(x, dtype=np.float64), np.asarray(z, dtype=np.float64)
    i, j = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64)
    f, g = x - i, z - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    a, b, c, d = i & 255, (i + 1) & 255, j & 255, (j + 1) & 255
    return (t[c, a] * (1 - f) + t[c, b] * f) * (1 - g) + (t[d, a] * (1 - f) + t[d, b] * f) * g


def fbm(x, z, seed, n=4):
    s = w = 0
    for k in range(n):
        s = s + rausch(x * 2.03 ** k + 17.3 * k, z * 2.03 ** k + 5.1 * k, seed + k) * .55 ** k
        w += .55 ** k
    return s / w


def stufe(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def d_rect(X, Z, r):
    """Abstand zu einem Rechteck (x0, z0, x1, z1), innen negativ."""
    dx = np.maximum(r[0] - X, X - r[2])
    dz = np.maximum(r[1] - Z, Z - r[3])
    return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0)


def flaeche(p):
    return .5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))


def _kreuzt(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def einfach(p):
    """Schneidet sich der Ring nirgends selbst?"""
    e = list(zip(p, p[1:] + p[:1]))
    return not any(_kreuzt(*e[i], *e[j]) for i in range(len(e)) for j in range(i + 2, len(e)) if (i, j) != (0, len(e) - 1))


def kontur(F, x0, z0, s):
    """Größter geschlossener Ring F = 0 (innen > 0) per Marching Squares, gegen den Uhrzeigersinn."""
    nxt = {}
    nz, nx = F.shape
    P = lambda i, j, k: (i, j, k)                             # Kante k: 0 waagerecht, 1 senkrecht ab Knoten (i, j)
    for j in range(nz - 1):
        for i in range(nx - 1):
            v = F[j, i] > 0, F[j, i + 1] > 0, F[j + 1, i + 1] > 0, F[j + 1, i] > 0
            if all(v) or not any(v):
                continue
            e = P(i, j, 0), P(i + 1, j, 1), P(i, j + 1, 0), P(i, j, 1)
            ein = [e[k] for k in range(4) if v[k] and not v[(k + 1) % 4]]
            aus = [e[k] for k in range(4) if not v[k] and v[(k + 1) % 4]]
            for a, b in zip(ein, aus if len(aus) == 1 or v[0] else aus[::-1]):
                nxt[a] = b
    ringe = []
    while nxt:
        a = s0 = next(iter(nxt))
        r = []
        while a in nxt:
            r.append(a)
            a = nxt.pop(a)
        if a == s0 and len(r) > 5:
            q = []
            for i, j, k in r:
                f0, f1 = F[j, i], F[j, i + 1] if k == 0 else F[j + 1, i]
                t = f0 / (f0 - f1)
                q.append((x0 + (i + (t if k == 0 else 0)) * s, z0 + (j + (t if k else 0)) * s))
            ringe.append(q if flaeche(q) > 0 else q[::-1])
    return max(ringe, key=flaeche) if ringe else None


def kantig(p, eps, schritt, zack, r):
    """Glatter Ring -> Bruchkante: gerade Splitterkanten, höchstens `schritt` lang, fein verzackt."""
    def rdp(q):
        if len(q) < 3:
            return q[:-1]
        (ax, az), (bx, bz) = q[0], q[-1]
        L = math.hypot(bx - ax, bz - az) or 1e-9
        d = [abs((bx - ax) * (z - az) - (bz - az) * (x - ax)) / L for x, z in q[1:-1]]
        m = max(range(len(d)), key=d.__getitem__)
        return rdp(q[:m + 2]) + rdp(q[m + 1:]) if d[m] > eps else q[:1]
    h = len(p) // 2
    q = rdp(p[:h + 1]) + rdp(p[h:] + p[:1])
    out = []
    for (ax, az), (bx, bz) in zip(q, q[1:] + q[:1]):
        L = math.hypot(bx - ax, bz - az)
        n = max(1, math.ceil(L / (schritt * r.uniform(.7, 1.2))))
        for i in range(n):
            t = i / n + (r.uniform(-.25, .25) / n if i else 0)
            o = r.uniform(-zack, zack) if i else 0
            out.append((ax + (bx - ax) * t - (bz - az) / max(L, 1e-9) * o, az + (bz - az) * t + (bx - ax) / max(L, 1e-9) * o))
    return out


def einzug(p, a, b, r, rand=None):
    """Ring um a bis b nach innen gerückt (schräge Bruchkante). Punkte auf der Hauskante x = rand bleiben dort."""
    n, w = len(p), [r.uniform(a, b) for _ in p]
    for f in (1, .6, .3, .1):
        out = []
        for i, (x, z) in enumerate(p):
            (ax, az), (bx, bz) = p[i - 1], p[(i + 1) % n]
            L = math.hypot(bx - ax, bz - az) or 1e-9
            q = (x - (bz - az) / L * w[i] * f, z + (bx - ax) / L * w[i] * f)
            if rand is not None and abs(x - rand) < 1e-6:
                q = (rand, z + math.copysign(w[i] * f, sum(c[1] for c in p) / n - z))
            out.append(q)
        if einfach(out) and flaeche(out) > 0:
            return out
    return None


def _innen(p, q):
    c = False
    for (ax, az), (bx, bz) in zip(p, p[1:] + p[:1]):
        if (az > q[1]) != (bz > q[1]) and q[0] < (bx - ax) * (q[1] - az) / (bz - az) + ax:
            c = not c
    return c


def kappe(p, x, links):
    """Ring an der Hauskante abschneiden; None, wenn er sie nicht genau zweimal schneidet."""
    drin = lambda q: q[0] > x + 1e-6 if links else q[0] < x - 1e-6
    out, n = [], 0
    for a, b in zip(p, p[1:] + p[:1]):
        if drin(a):
            out.append(a)
        if drin(a) != drin(b):
            t = (x - a[0]) / (b[0] - a[0])
            out.append((x, a[1] + (b[1] - a[1]) * t))
            n += 1
    return out if n == 2 else None


# ---- Planung -------------------------------------------------------------------------------------------
class Plan:
    """Schadensplan eines Hauses. stellen: dicts mit ringe = [Rand oben, Rand unten, Kernloch oben, Kernloch unten]."""


def sperren(S, ups):
    """Belegte Rechtecke der Obergeschosse: Einfassungen, Erker, Gesimse, Läden, Eckquader, S["alt"]["sperr"]."""
    W, F, top, out = S["W"], S["F"], S["top"], []
    for k, i, x, z, q in ups:
        w, hh, st = q["w"] / 2, q["h"], q.get("st")
        a, o = {"bogen": (.19, .19), "rahmen": (.12, .12), "sturz": (.26, .38), "giebel": (.32, .98), "gesims": (.32, .50),
                "schlicht": (.28, .30)}.get(st, (.02, .02))
        out.append((x - w - max(a, .18), z - .10, x + w + max(a, .18), z + hh + o))
        if st == "bogen":
            out.append((x - .16, z, x + .16, z + hh + .29))
        if q.get("laden"):
            out.append((x - 2 * w - .04, z - .02, x + 2 * w + .04, z + hh + .02))
    e = S.get("erker")
    if e:
        zt = F[e["k"][-1] + 1] - .1 if e["k"][-1] + 1 < len(F) else top - 1.1
        out.append((e["x"] - 1.62, F[e["k"][0]] - 1.2, e["x"] + 1.62, zt + .22))
        out.append((e["x"] - 1.0, zt, e["x"] + 1.0, zt + 1.3))
    for z, hh, d in S.get("gesimse", ()):
        out.append((-.1, z, W + .1, z + hh))
    if S.get("kranz"):
        out.append((-.1, top - (1.02 if S["kranz"] in ("konsolen", "zahn") else .68 if S["kranz"] == "ziegel" else .27), W + .1, top + .1))
    if S.get("quader"):
        out += [(-.1, F[1], .6, top), (W - .6, F[1], W + .1, top)]
    return out + list(S["alt"].get("sperr", ()))


def _stelle(r, seed, art, cx, cz, w, h, feld, grenze, W):
    """Eine Bruchstelle; None, wenn sie nicht passt. art 'kante' darf über die Hauskante laufen."""
    s, a, b = .014, w / 2, h / 2
    m = min(a, b)
    x0, z0 = cx - a * 1.7, cz - b * 1.7
    X, Z = np.meshgrid(x0 + np.arange(int(a * 3.4 / s) + 2) * s, z0 + np.arange(int(b * 3.4 / s) + 2) * s)
    u, v = (X - cx) / a, (Z - cz) / b
    e = 2.6
    f = (1 - (np.abs(u) ** e + np.abs(v) ** e) ** (1 / e)) * m
    f += (rausch(X / .23, Z / .20, seed) - .5) * min(.9 * m, .16) + (rausch(X / .075, Z / .065, seed + 1) - .5) * .055 + (rausch(X / .03, Z / .03, seed + 2) - .5) * .016
    frei = np.full(X.shape, 9.0)
    for q in feld:
        frei = np.minimum(frei, d_rect(X, Z, q))
    frei = np.minimum(np.minimum(frei, Z - grenze[0]), grenze[1] - Z)
    if art != "kante":
        frei = np.minimum(np.minimum(frei, X - .05), W - .05 - X)
    f = np.minimum(f, frei - .014 - .02 * rausch(X / .06, Z / .06, seed + 3))
    f[0], f[-1], f[:, 0], f[:, -1] = -1, -1, -1, -1
    rand = None if art != "kante" else (0.0 if cx < W / 2 else W)

    def ring(F, eps):
        p = kontur(F, x0, z0, s)
        if p is None or len(p) < 8:
            return None
        p = kantig(p, eps, .032, .0035, r)
        if rand is not None:
            p = kappe(p, rand, rand == 0) or p
        return p if einfach(p) else None

    p0 = ring(f, .005)
    if not p0 or flaeche(p0) < .006 or (rand is not None and sum(abs(q[0] - rand) < 1e-6 for q in p0) != 2):
        return None
    p1 = einzug(p0, .003, .011, r, rand)
    if not p1:
        return None
    ringe = [p0, p1]
    if m > .085:                                              # Kern liegt frei, wo der Unterputz mitgekommen ist
        g = f - m * r.uniform(.26, .42) + (rausch(X / .19 + 7, Z / .17, seed + 4) - .5) * min(m * .9, .20) + (rausch(X / .05, Z / .05, seed + 5) - .5) * .035
        g = np.minimum(g, f - .032)
        q0 = kontur(g, x0, z0, s)
        if q0 and flaeche(q0) > .008:
            q0 = kantig(q0, .005, .034, .004, r)
            if rand is not None:
                c = kappe(q0, rand, rand == 0)
                q0 = c if c else (q0 if all((q[0] > .02 if rand == 0 else q[0] < W - .02) for q in q0) else None)
            q1 = einzug(q0, .003, .013, r, rand) if q0 and einfach(q0) else None
            if q1:
                ringe += [q0, q1]
    return dict(art=art, ringe=ringe, flaeche=flaeche(p0), kern=flaeche(ringe[2]) if len(ringe) > 2 else 0, rand=rand,
                box=(min(q[0] for q in p0), min(q[1] for q in p0), max(q[0] for q in p0), max(q[1] for q in p0)))


def plan(S, ups, oben=None):
    """Legt Schäden, Flicken und Risse fest. ups: strasse.upper_openings(S); oben(x): Oberkante der Attika."""
    A, P = S["alt"], Plan()
    name = S["name"].removeprefix("fern_")
    seed = zlib.crc32(f"{name}{A.get('seed', 0)}".encode())
    r = random.Random(seed)
    W, F, top = S["W"], S["F"], S["top"]
    P.name, P.S, P.ups, P.W, P.z0, P.top, P.seed = name, S, ups, W, F[1], top, seed & 0xffff
    P.oben = oben or (lambda x: np.full(np.shape(x), top))
    P.z1 = math.ceil(float(np.max(P.oben(np.linspace(0, W, 200)))) * 10) / 10
    P.sperr = sperren(S, ups)
    gross = S.get("gesimse", ())
    kand = []
    for k, i, x, z, q in ups:                                 # unter Sohlbankecken
        for s in (-1, 1):
            if not q.get("door"):
                w, h = r.uniform(.30, .62), r.uniform(.30, .60)
                kand.append(("bank", x + s * (q["w"] / 2 + .12 - w * .15), z - .10 - h * .46, w, h))
    for z, hh, d in gross:                                    # Spritzwasser über Gesimsen
        for _ in range(5):
            w, h = r.uniform(.5, 1.25), r.uniform(.28, .52)
            kand.append(("gesims", r.uniform(.4, W - .4), z + hh + .02 + h * .46, w, h))
    for x in (0, W):                                          # Hauskante
        for _ in range(3):
            kand.append(("kante", x, r.uniform(F[1] + .6, top - .8), r.uniform(.34, .62), r.uniform(.45, 1.0)))
    if S["dach"] in ("trauf", "mansarde"):                                  # neben dem Fallrohr
        for _ in range(3):
            kand.append(("rohr", W - .36, r.uniform(F[1] + .6, top - 1.0), r.uniform(.22, .36), r.uniform(.4, .9)))
    ob = min([top] + [q[1] for q in P.sperr if q[0] < 0 and q[1] > top - 1.2])
    for _ in range(6):                                        # unter der Attika
        w, h = r.uniform(.4, 1.0), r.uniform(.24, .45)
        kand.append(("attika", r.uniform(.5, W - .5), ob - .03 - h * .5, w, h))
    for _ in range(10):                                       # freie Fläche, klein bis handgroß
        kand.append(("feld", r.uniform(.3, W - .3), r.uniform(F[1] + .5, top - .5), r.uniform(.12, .30), r.uniform(.12, .26)))
    r.shuffle(kand)
    P.stellen = []
    N = A.get("stellen", 7)
    netto = W * (top - F[1]) - sum((q[2] - q[0]) * (q[3] - q[1]) for q in P.sperr if q[0] >= 0 and q[3] <= top + 1.5)
    P.netto = max(netto, 10)                                  # sichtbare Putzfläche ohne Einfassungen, Erker und Gesimse
    ziel = A.get("anteil", .034) * P.netto

    mass = min(1, max(.65, math.sqrt(ziel / 1.3)))              # kleine Häuser bekommen kleinere Stellen

    def setze(c, bel):
        art, cx, cz, w, h = c
        w, h = w * mass, h * mass
        for f in (1, .82, .66):
            bx = (cx - w * f / 2, cz - h * f / 2, cx + w * f / 2, cz + h * f / 2)
            if any(bx[0] < q[2] + .30 and bx[2] > q[0] - .30 and bx[1] < q[3] + .30 and bx[3] > q[1] - .30 for q in bel):
                return None
            t = _stelle(r, r.randrange(1 << 16), art, cx, cz, w * f, h * f, P.sperr, (F[1] + .012, top - .03), W)
            if t and t["flaeche"] > .42 * w * h * f * f * (.5 if art == "kante" else 1):
                return t
        return None

    if A.get("orte"):                                         # Lage von Hand: [(art, x, z, w, h)]
        kand = list(A["orte"])
    muss = ["gesims", "bank", "kante", "attika", "bank", "rohr"]
    if not A.get("orte"):
        w, h = r.uniform(1.05, 1.2), r.uniform(.56, .70)      # eine große Stelle, wo Platz ist
        kand = [("gesims" if z < F[1] + 1 else "feld", x, z, w, h) for z in (F[1] + .32, *[f + .25 for f in F[2:]]) for x in r.sample([.7 + i * (W - 1.4) / 12 for i in range(13)], 13)] + kand
        muss = ["gross"] + muss
    while kand and len(P.stellen) < N:
        art = muss.pop(0) if muss else None
        wahl = [c for c in kand if (c[3] > 1.04 and c[4] > .55 if art == "gross" else c[0] == art and c[3] < 1.0)] if art else [c for c in kand if c[3] < 1.0]
        if art is None and sum(t["flaeche"] for t in P.stellen) > ziel:
            wahl = [c for c in kand if c[0] == "feld" and c[3] < .4]
        if A.get("orte"):
            wahl = kand[:1]
        for c in wahl:
            kand.remove(c)
            t = setze(c, [q["box"] for q in P.stellen])
            if t:
                P.stellen.append(t)
                break
        else:
            if not art:
                break
    P.flicken = _flicken(P, r, A.get("flicken", 3))
    P.risse = _risse(P, r)
    return P


def _flicken(P, r, n):
    out = []
    bel = [t["box"] for t in P.stellen]
    for _ in range(900):
        if len(out) == n:
            break
        w, h = r.uniform(.50, 1.05), r.uniform(.45, .90)
        x, z = r.uniform(.15, P.W - .15 - w), r.uniform(P.z0 + .1, P.top - .15 - h)
        q = (x, z, x + w, z + h)
        if any(q[0] < b[2] + .12 and q[2] > b[0] - .12 and q[1] < b[3] + .10 and q[3] > b[1] - .10 for b in bel + P.sperr):
            continue
        bel.append(q)
        out.append(dict(box=q, ton=r.choice((.62, .8, 1.0)), seed=r.randrange(1 << 16)))
    return out


def _risse(P, r):
    """[(x0, z0, x1, z1, b0, b1)] Rissstücke mit Breite an beiden Enden in Metern."""
    seg = []
    sp = [(q[0] + .015, q[1] + .008, q[2] - .015, q[3] - .015) for q in P.sperr]
    loch = [t["ringe"][0] for t in P.stellen]

    def frei(x, z, tiefe=0):
        return 0 < x < P.W and P.z0 < z < P.top + .5 and not any(q[0] < x < q[2] and q[1] < z < q[3] for q in sp) and not any(_innen(p, (x, z)) for p in loch)

    def lauf(x, z, a, L, b, zweig=2, zug=0.0):
        s, a0, n = 0, a, 0
        while s < L:
            d = r.uniform(.008, .032)
            a += r.gauss(0, .34) + (a0 - a) * .30 + zug * math.sin(s * 5)
            nx, nz = x + d * math.cos(a), z + d * math.sin(a)
            if not frei(nx, nz):
                if n:
                    break
                x, z, s = nx, nz, s + d
                continue
            t0, t1 = 1 - s / L, max(0, 1 - (s + d) / L)
            w = lambda t: b * t ** .6 * r.uniform(.65, 1.25) + .0002
            seg.append((x, z, nx, nz, w(t0) if not n else seg[-1][5], w(t1)))
            if zweig and n > 3 and r.random() < .045:
                lauf(nx, nz, a + r.choice((-1, 1)) * r.uniform(.5, 1.1), (L - s) * r.uniform(.2, .6), b * t0 ** .6 * .6, zweig - 1)
            x, z, s, n = nx, nz, s + d, n + 1

    for k, i, x, z, q in P.ups:                               # schräg aus den Fensterecken
        w = q["w"] / 2
        for s in (-1, 1):
            if r.random() < .7:
                lauf(x + s * (w + .16), z - .11, math.radians(-90 + s * r.uniform(20, 50)), r.uniform(.30, .85), r.uniform(.0012, .0030))
            if r.random() < .65:
                y = z + q["h"] - (q.get("rise", w) * .45 if q.get("t") == "arch" else 0)
                lauf(x + s * (w + .10), y + .1, math.radians(90 - s * r.uniform(28, 55)), r.uniform(.35, 1.2), r.uniform(.0014, .0038))
    for t in P.stellen:                                       # aus den Spitzen der Schäden
        p = t["ringe"][0]
        cx, cz = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
        for q in r.sample(p, min(len(p), 2 + int(t["flaeche"] * 6))):
            lauf(q[0], q[1], math.atan2(q[1] - cz, q[0] - cx) + r.uniform(-.4, .4), r.uniform(.08, .45), r.uniform(.0008, .0024), 1)
    for f in P.S["F"][2:]:                                    # langer Riss auf Deckenhöhe
        if r.random() < .7:
            lauf(r.uniform(.05, P.W * .6), f + r.uniform(-.1, .2), r.uniform(-.12, .12), r.uniform(.8, 2.2), r.uniform(.0008, .0018))
    n0 = len(seg)
    P.netze = []
    for _ in range(60):                                       # Haarrissnetze: Läufer enden, wo sie auf andere treffen
        if len(P.netze) == 3:
            break
        x, z, R = r.uniform(.3, P.W - .3), r.uniform(P.z0 + .3, P.top - .3), r.uniform(.28, .5)
        if not all(frei(x + R * .8 * math.cos(a), z + R * .8 * math.sin(a)) for a in range(6)):
            continue
        P.netze.append((x, z, R))
        n, netz = int(R * R * 900), {}
        pkt = [(x + r.uniform(-1.3, 1.3) * R, z + r.uniform(-1.3, 1.3) * R) for _ in range(n)]
        for i, (ax, az) in enumerate(pkt):                    # Zellen eines unregelmäßigen Netzes (Voronoi durch Halbebenen)
            zelle = [(x - 2 * R, z - 2 * R), (x + 2 * R, z - 2 * R), (x + 2 * R, z + 2 * R), (x - 2 * R, z + 2 * R)]
            for j, (bx, bz) in enumerate(pkt):
                if i != j:
                    s = lambda q: (q[0] - (ax + bx) / 2) * (bx - ax) + (q[1] - (az + bz) / 2) * (bz - az)
                    neu = []
                    for u, v in zip(zelle, zelle[1:] + zelle[:1]):
                        if s(u) <= 0:
                            neu.append(u)
                        if (s(u) <= 0) != (s(v) <= 0):
                            t = s(u) / (s(u) - s(v))
                            neu.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                    zelle = neu
            for u, v in zip(zelle, zelle[1:] + zelle[:1]):
                u, v = sorted((u, v))
                netz[tuple(round(c, 4) for c in u + v)] = (u, v)
        netz, kanten = [], [netz[k] for k in sorted(netz)]
        for u, v in kanten:
            L, k = math.dist(u, v), math.dist(((u[0] + v[0]) / 2, (u[1] + v[1]) / 2), (x, z)) / R
            if k > 1 or L < .004 or r.random() < .06 + .55 * k ** 4:
                continue
            m = max(1, round(L / .018))
            q = [(u[0] + (v[0] - u[0]) * i / m + (r.gauss(0, .0032) if 0 < i < m else 0), u[1] + (v[1] - u[1]) * i / m + (r.gauss(0, .0032) if 0 < i < m else 0)) for i in range(m + 1)]
            b = r.uniform(.0003, .0008) * (1.15 - .7 * k)
            netz += [(*a, *c, b, b) for a, c in zip(q, q[1:]) if frei(*a) and frei(*c)]
        seg += netz
    P.haar = len(seg) - n0
    return seg


# ---- Geometrie -----------------------------------------------------------------------------------------
def haut(b, P, loecher, vorn, tief, laibung, innen="wand_innen", unter="unterputz", kern="ziegel_alt"):
    """Obergeschosswand F[1] bis top mit Putzhaut in den MeshBuilder b.

    loecher: Öffnungsringe [(x, z)]; vorn: Material der Putzfläche (y = 0); tief: Wanddicke; laibung: Material der Laibungen und Seiten.
    Alle Flächen als ausgerichtete Blätter, damit to_mesh nichts verschweißt oder umdreht."""
    W, z0, z1 = P.W, P.z0, P.top

    def f(pts, n, mat):
        a, c, d = (Vector(p) for p in (pts[0], pts[1], pts[2]))
        if (c - a).cross(d - a).dot(Vector(n)) < 0:
            pts = pts[::-1]
        b.face(pts, mat, sheet=True)

    def platte(ringe, y, n, mat, je=None):
        fl = [q for l in ringe for q in l]
        for t in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in l] for l in ringe]):
            p = [fl[a] for a in t]
            if abs(flaeche(p)) > 1e-9:
                f([(q[0], y, q[1]) for q in p], n, mat)

    aussen = [(0, z0), (W, z0), (W, z1), (0, z1)]
    seite = {0.0: [], W: []}
    innenloch = []
    for t in P.stellen:
        if t["rand"] is None:
            innenloch.append(t["ringe"][0])
            continue
        x = t["rand"]                                         # Stelle an der Hauskante: Umriss dort einkerben
        t_ = _offen(t["ringe"][0], x)
        seite[x].append((min(t_[0][1], t_[-1][1]), t))
        t["kerbe"] = t_
    if any(seite.values()):
        aussen = [(0, z0), (W, z0)]
        for _, t in sorted(seite[W], key=lambda q: q[0]):
            k = t["kerbe"]
            aussen += k if k[0][1] < k[-1][1] else k[::-1]
        aussen += [(W, z1), (0, z1)]
        for _, t in sorted(seite[0.0], key=lambda q: -q[0]):
            k = t["kerbe"]
            aussen += k if k[0][1] > k[-1][1] else k[::-1]
    platte([aussen] + list(loecher) + innenloch, 0, (0, -1, 0), vorn)
    platte([[(0, z0), (W, z0), (W, z1), (0, z1)]] + list(loecher), tief, (0, 1, 0), innen)
    for l in loecher:                                         # Laibungen, Normale zur Öffnung hin
        s = 1 if flaeche(l) > 0 else -1
        for p, q in zip(l, l[1:] + l[:1]):
            f([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], tief, q[1]), (p[0], tief, p[1])], (-(q[1] - p[1]) * s, 0, (q[0] - p[0]) * s), laibung)
    f([(0, 0, z1), (W, 0, z1), (W, tief, z1), (0, tief, z1)], (0, 0, 1), laibung)
    f([(0, 0, z0), (W, 0, z0), (W, tief, z0), (0, tief, z0)], (0, 0, -1), laibung)
    for x, st in seite.items():                               # Hausseiten folgen dem Profil der Kerben
        p = [(0.0, z0)]
        for _, t in sorted(st, key=lambda q: q[0]):
            u, o = [], []
            for ring, y in zip(t["ringe"], (0, UNTER, UNTER, KERN)):
                h = sorted(q[1] for q in ring if abs(q[0] - x) < 1e-6)
                if len(h) == 2:
                    u.append((y, h[0]))
                    o.append((y, h[1]))
            p += u + o[::-1]
        p += [(0.0, z1), (tief, z1), (tief, z0)]
        for d in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in p]]):
            f([(x, p[a][0], p[a][1]) for a in d], (-1 if x == 0 else 1, 0, 0), laibung)
    for t in P.stellen:
        R, x = t["ringe"], t["rand"]
        for o, u, yo, yu in [(R[0], R[1], 0, UNTER)] + ([(R[2], R[3], UNTER, KERN)] if len(R) > 2 else []):
            for i in range(len(o)):
                j = (i + 1) % len(o)
                if x is not None and abs(o[i][0] - x) < 1e-6 and abs(o[j][0] - x) < 1e-6:
                    continue                                  # offen zur Hausseite
                m = [((o[c][0] * .45 + u[c][0] * .55), yo + (yu - yo) * (.30 + .35 * ((c * 7919) % 11) / 11), (o[c][1] * .45 + u[c][1] * .55)) for c in (i, j)]
                A, B, C, D = (o[i][0], yo, o[i][1]), (o[j][0], yo, o[j][1]), (u[j][0], yu, u[j][1]), (u[i][0], yu, u[i][1])
                for q in ([A, B, m[1]], [A, m[1], m[0]], [m[0], m[1], C], [m[0], C, D]):
                    f(q, (0, -1, 0), unter)
        platte([R[1]] + ([R[2]] if len(R) > 2 and not _amrand(R[2], x) else []), UNTER, (0, -1, 0), unter) if not (len(R) > 2 and _amrand(R[2], x)) else \
            platte([_kerbring(R[1], R[2], x)], UNTER, (0, -1, 0), unter)
        if len(R) > 2:
            platte([R[3]], KERN, (0, -1, 0), kern)


def _amrand(p, x):
    return x is not None and any(abs(q[0] - x) < 1e-6 for q in p)


def _offen(p, x):
    """Ring an der Hauskante aufgetrennt: Punktfolge von Kantenpunkt zu Kantenpunkt."""
    n = len(p)
    i = next(i for i in range(n) if abs(p[i][0] - x) < 1e-6 and abs(p[(i + 1) % n][0] - x) < 1e-6)
    return p[i + 1:] + p[:i + 1]


def _kerbring(a, c, x):
    """Fläche zwischen zwei an der Hauskante offenen Ringen."""
    a, c = _offen(a, x), _offen(c, x)
    if (a[0][1] < a[-1][1]) != (c[0][1] < c[-1][1]):
        c = c[::-1]
    return a + c[::-1]


# ---- Maske ---------------------------------------------------------------------------------------------
def _naehe(shape, px, z1, segs, R):
    """Abstand, Vektor und Zusatzwert zum nächsten Streckenstück, nur im Umkreis R gerechnet. Zeile 0 = oben (z1)."""
    D = np.full(shape, 9.0, np.float32)
    VX, VZ, B = (np.zeros(shape, np.float32) for _ in range(3))
    for ax, az, bx, bz, b0, b1 in segs:
        i0, i1 = max(0, int((min(ax, bx) - R) * px)), min(shape[1], int((max(ax, bx) + R) * px) + 2)
        j0, j1 = max(0, int((z1 - max(az, bz) - R) * px)), min(shape[0], int((z1 - min(az, bz) + R) * px) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        X = (np.arange(i0, i1) + .5) / px
        Z = z1 - (np.arange(j0, j1)[:, None] + .5) / px
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / max(dx * dx + dz * dz, 1e-12), 0, 1)
        vx, vz = ax + t * dx - X, az + t * dz - Z
        d = np.hypot(vx, vz)
        w = (slice(j0, j1), slice(i0, i1))
        k = d < D[w]
        for F, v in ((D, d), (VX, vx), (VZ, vz), (B, b0 + (b1 - b0) * t)):
            F[w][k] = np.broadcast_to(v, k.shape)[k]
    return D, VX, VZ, B


def maske(P, ordner):
    """Schreibt <name>.png und <name>_risse.png samt Importvorgaben. Rückgabe: Zeile für materials.gd."""
    from PIL import Image, ImageDraw
    W, z1, H, r, sd = P.W, P.z1, P.z1 - P.z0, random.Random(P.seed), P.seed
    px = min(PX, 2048 / W, 4096 / H)
    nx, nz = round(W * px), round(H * px)
    xs, zs = (np.arange(nx) + .5) / nx * W, z1 - (np.arange(nz) + .5) / nz * H
    X, Z = np.meshgrid(xs, zs)
    ob = P.oben(xs)
    frei = [q for q in P.sperr if q[0] >= -.05 or q[2] < W]
    # Läufer: einzelne Rinnsale mit eigener Länge, leichtem Schlingern und Tropfnase
    klar, kalk = np.ones((nz, nx), np.float32), np.ones((nz, nx), np.float32)

    def rinne(F, x, z, L, s, a):
        ende = max([q[3] for q in P.sperr if q[0] < x < q[2] and q[3] < z - .03] + [P.z0])
        L = min(L, z - ende)
        if L < .04:
            return
        j0, j1 = max(0, int((z1 - z) * px)), min(nz, int((z1 - z + L) * px) + 1)
        i0, i1 = max(0, int((x - .10) * px)), min(nx, int((x + .10) * px))
        if j1 - j0 < 4 or i1 - i0 < 2:
            return
        t = np.linspace(0, 1, j1 - j0)[:, None]
        c = x + .011 * (rausch(t * L * 5, t * 0 + x * 9, sd) - .5) + .004 * (rausch(t * L * 23, t * 0 + x * 31, sd) - .5)
        b = s * (1.15 - .55 * t) * (1 + .5 * np.exp(-((t - .965) / .025) ** 2))
        v = a * (stufe(0, .02, t) * (1 - t) ** .65 * (.65 + .5 * rausch(t * L * 7, t * 0 + x * 51, sd)) + .28 * np.exp(-((t - .955) / .03) ** 2))
        F[j0:j1, i0:i1] *= 1 - np.clip(v * np.exp(-((X[j0:j1, i0:i1] - c) / b) ** 2), 0, .95)

    def quelle(x, z, br, n, L, a, F=None):
        for _ in range(n):
            u = max(-1, min(1, r.gauss(0, .45)))
            rinne(klar if F is None else F, x + u * br, z + r.uniform(0, .02), L * r.uniform(.25, 1.1) * (1 - .5 * abs(u)), r.choice((.004, .006, .009, .016, .03)), a * r.uniform(.35, 1))

    russ = np.zeros((nz, nx), np.float32)
    n1, n2 = fbm(X * 1.7, Z * 1.1, sd + 40), fbm(X * 9, Z * 7, sd + 50, 3)
    for k, i, x, z, q in P.ups:
        X1 = q["w"] / 2 + .16
        for s in (-1, 1):                                     # Wasser tropft an den Bankenden ab
            quelle(x + s * (X1 - .02), z - .10, .07, r.randint(9, 15), r.uniform(.55, 1.5), .60)
        quelle(x, z - .10, X1 * .9, r.randint(5, 9), r.uniform(.2, .45), .30)
        d = d_rect(X, Z, (x - X1 + .05, z - .16, x + X1 - .05, z - .10))
        russ = np.maximum(russ, .62 * np.exp(-np.maximum(d, 0) / .075) * (Z < z - .08) * (.55 + .9 * n2))
    for q in P.sperr:                                         # Dreckfuge rund um Einfassungen und Erker
        if q[0] >= 0:
            russ = np.maximum(russ, .38 * np.exp(-np.maximum(d_rect(X, Z, q), 0) / .035) * n2 * 1.5)
    if P.S.get("erker"):
        e = P.S["erker"]["x"]
        for s in (-1, 1):
            quelle(e + s * 1.60, P.sperr[len(P.ups) and next(i for i, q in enumerate(P.sperr) if abs(q[0] - e + 1.62) < 1e-6)][3] - .3, .05, 10, 3.2, .34)
    d = np.maximum(ob[None, :] - .10 - Z, 0)                  # unter Abdeckung oder Hauptgesims: Rußsaum und Läufer
    russ = np.maximum(russ, (.70 * np.exp(-d / .16) + .30 * np.exp(-d / .7)) * (.35 + 1.1 * n1) * (.55 + .8 * n2))
    for _ in range(int(W * 9)):
        x = r.uniform(.02, W - .02)
        quelle(x, float(np.interp(x, xs, ob)) - .09, .05, 1, r.choice((.3, .5, .9, 1.8)), .55)
    for q in P.sperr:                                         # über Gesimsen Spritzwasser, darunter Ruß
        if q[0] < 0 and q[2] > W:
            h = Z - q[3]
            russ = np.maximum(russ, .60 * np.exp(-np.maximum(h, 0) / .11) * (h > -.02) * (.3 + 1.3 * n2))
            if q[1] > P.z0 + .3:
                h = q[1] - Z
                russ = np.maximum(russ, .75 * np.exp(-np.maximum(h, 0) / .22) * (h > -.02) * (.5 + .9 * n2))
                for _ in range(int(W * 5)):
                    quelle(r.uniform(.02, W - .02), q[1], .04, 1, r.choice((.2, .4, .8)), .5)
    if P.S["dach"] in ("trauf", "mansarde"):                                # Fallrohr: Schatten und undichte Muffen
        russ = np.maximum(russ, .45 * np.exp(-np.abs(X - W + .14) / .07) * (.4 + n2))
        for q in range(2, int(P.top / 2.2) + 1):
            quelle(W - .14, q * 2.2, .06, 10, 1.3, .6)
    for t in P.stellen:                                       # unter Schäden wäscht Kalk aus, dazu etwas Schmutz
        x0, zu, x1, _ = t["box"]
        for _ in range(int(3 + (x1 - x0) * 14)):
            p = r.choice([q for q in t["ringe"][0] if q[1] < (t["box"][1] + t["box"][3]) / 2])
            quelle(p[0], p[1] - .004, .01, 1, r.uniform(.15, .8), .55, kalk if r.random() < .6 else klar)
    # Verwitterung: großflächig, geschützt satt, frei ausgewaschen
    hell = .5 + .55 * (fbm(X * .45, Z * .33, sd + 60, 5) - .5) + .30 * (fbm(X * 3.1, Z * .55, sd + 70, 3) - .5)
    schutz = np.ones_like(X)
    for q in frei:
        schutz = np.minimum(schutz, .35 + np.maximum(d_rect(X, Z, q), 0) * 1.6)
    hell = hell + .10 * (np.clip(schutz, 0, 1) - .6) + .42 * (1 - kalk)
    schmutz = 1 - klar * (1 - np.clip(russ, 0, .9)) * (1 - .22 * stufe(.52, .78, n1))
    # Abstand zum Schadensrand, innen 0
    segs = [(*p, *q, 0, 0) for t in P.stellen for p, q in zip(t["ringe"][0], t["ringe"][0][1:] + t["ringe"][0][:1])]
    D = _naehe((nz, nx), px, z1, segs, R_RAND)[0]
    im = Image.new("L", (nx, nz))
    dr = ImageDraw.Draw(im)
    for t in P.stellen:
        dr.polygon([(q[0] * px, (z1 - q[1]) * px) for q in t["ringe"][0]], fill=255)
    D[np.asarray(im) > 0] = 0
    fl = np.zeros((nz, nx), np.float32)
    for q in P.flicken:                                       # mit der Kelle aufgezogen: gerundet, leicht wellig
        x0, za, x1, zb = q["box"]
        d = d_rect(X, Z, (x0 + .16, za + .16, x1 - .16, zb - .16)) - .09 + .17 * (rausch(X * 3.4, Z * 3.4, q["seed"]) - .5) + .016 * (rausch(X * 17, Z * 17, q["seed"] + 1) - .5)
        fl = np.maximum(fl, q["ton"] * stufe(.006, -.006, d))
    aus = lambda *k: Image.fromarray((np.clip(np.dstack(k), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    os.makedirs(ordner, exist_ok=True)
    aus(schmutz, hell, D / R_RAND, fl).save(os.path.join(ordner, P.name + ".png"))
    pr = min(PX_R, 2048 / W, 2048 / H)
    mx, mz = round(W * pr), round(H * pr)
    D, VX, VZ, B = _naehe((mz, mx), mx / W, z1, P.risse, R_ABST + .01)
    fern = D > R_VEK * 1.35                                   # außerhalb nur noch der Abstand
    VX[fern] = VZ[fern] = 0
    aus(.5 + VX / R_VEK / 2, .5 + VZ / R_VEK / 2, D / R_ABST, B / R_BREIT).save(os.path.join(ordner, P.name + "_risse.png"))
    for n, modus, hq in ((P.name, 2, "true"), (P.name + "_risse", 0, "false")):     # BC7 bzw. unkomprimiert, linear, mit Mipmaps
        ziel = os.path.join(ordner, n + ".png.import")
        if not os.path.exists(ziel):
            open(ziel, "w").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n[params]\n\n'
                                  f"compress/mode={modus}\ncompress/high_quality={hq}\ncompress/normal_map=2\nmipmaps/generate=true\nroughness/mode=1\n"
                                  "process/fix_alpha_border=false\nprocess/premult_alpha=false\nprocess/size_limit=0\ndetect_3d/compress_to=0\n")
    return f'"fassade": "{P.name}", "feld": Vector3({W}, {P.z0}, {round(H, 3)})'


def bericht(P):
    a = sum(t["flaeche"] for t in P.stellen)
    return f"{len(P.stellen)} Stellen, {a:.2f} m2 = {a / P.netto * 100:.1f} % der sichtbaren Putzfläche: " + ", ".join(
        f"{t['art']} {t['box'][2] - t['box'][0]:.2f}x{t['box'][3] - t['box'][1]:.2f} bei ({(t['box'][0] + t['box'][2]) / 2:.2f}, {(t['box'][1] + t['box'][3]) / 2:.2f})" for t in P.stellen) + \
        f"; {len(P.flicken)} Flicken, {len(P.risse)} Rissstücke, {len(P.netze)} Netze"
