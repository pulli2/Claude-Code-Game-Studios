"""Architektur für den Bahnhof: Wände mit Öffnungen, Fenster, Gesimse, Geländer, Böden, Decken."""
from bahnmoebel import *  # noqa: F401,F403


def bogen(c, w, u, h, r=0.0, n=16):
    """Öffnung (x, z) gegen den Uhrzeigersinn: Breite w um c, Unterkante u, gerade Höhe h, Bogenstich r."""
    a = w / 2
    p = [(c - a, u), (c + a, u), (c + a, u + h)]
    if r > 0:
        R = (a * a + r * r) / (2 * r)
        m = u + h + r - R
        t = math.asin(min(1, a / R)) if r <= a else math.pi - math.asin(a / R)
        p += [(c + R * math.sin(t - 2 * t * i / n), m + R * math.cos(t - 2 * t * i / n)) for i in range(1, n)]
    return p + [(c - a, u + h)]


def bogen_z(x, c, w, u, h, r):
    """Oberkante der Öffnung an der Stelle x."""
    if r <= 0:
        return u + h
    a = w / 2
    R = (a * a + r * r) / (2 * r)
    return u + h + r - R + math.sqrt(max(R * R - (x - c) ** 2, 0))


def loch(c, w, u, h, r=0.0, offen=False, laibung=None, ohne=False):
    """Öffnung für mauer(); offen: begehbar, ohne: weder Laibung noch Kollision."""
    return dict(c=c, w=w, u=u, h=h, r=r, offen=offen, laibung=laibung, ohne=ohne)


def mauer(H, zone, p0, p1, z0, z1, t, ma, mi, loecher=(), oben=None, innen=None, koll=True, enden=(True, True), laibung=None):
    """Wand von p0 nach p1; außen ist rechts der Laufrichtung (bei +x also -y). oben: eigener Umriss der Oberkante [(s, z)].
    innen: [(s0, s1, Material)] teilt die Innenseite nach Räumen."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    rz = math.atan2(*(p1 - p0)[::-1])
    T = at(p0[0], p0[1], 0, rz)
    b = H.z(zone)
    oben = oben or [(L, z1), (0, z1)]
    umriss = [(0, z0), (L, z0)] + oben
    L3 = lambda l, y: [(a, y, c) for a, c in l]
    H_ = [bogen(q["c"], q["w"], q["u"], q["h"], q["r"], 16 if q["w"] < 5 else 32) for q in loecher]
    b.add(Netz().flat(L3(umriss, 0), ma, [L3(l, 0) for l in H_], n=(0, -1, 0)), T)
    if innen is None:
        b.add(Netz().flat(L3(umriss, t), mi, [L3(l, t) for l in H_], n=(0, 1, 0)), T)
    else:
        for a, c, m in innen:
            hs = [l for q, l in zip(loecher, H_) if a - .01 < q["c"] < c + .01]
            b.add(Netz().flat(L3([(a, z0), (c, z0), (c, z1), (a, z1)], t), m, [L3(l, t) for l in hs], n=(0, 1, 0)), T)
    for q, l in zip(loecher, H_):
        if q["ohne"]:
            continue
        m = q["laibung"] or laibung or ma
        mit = np.mean(np.array(l), 0)
        for (xa, za), (xb, zb) in zip(l, l[1:] + l[:1]):
            if zb == za == q["u"] and q["offen"] and q["u"] <= z0 + .01:
                continue
            d = np.array([mit[0] - (xa + xb) / 2, 0, mit[1] - (za + zb) / 2])
            e = np.array([xb - xa, 0, zb - za])
            nn = np.array([-e[2], 0, e[0]])
            nn = nn if nn @ d > 0 else -nn
            b.add(Netz().flat([(xa, 0, za), (xb, 0, zb), (xb, t, zb), (xa, t, za)], m, n=nn), T)
    for k, (s, n) in enumerate(((0, -1), (L, 1))):
        if enden[k]:
            zt = oben[-1][1] if k == 0 else oben[0][1]
            b.add(Netz().flat([(s, 0, z0), (s, t, z0), (s, t, zt), (s, 0, zt)], ma, n=(n, 0, 0)), T)
    for (xa, za), (xb, zb) in zip(oben[:-1], oben[1:]):
        b.add(Netz().flat([(xa, 0, za), (xb, 0, zb), (xb, t, zb), (xa, t, za)], ma, n=(0, 0, 1)), T)
    if koll:
        cuts = sorted({0, L} | {v for q in loecher if not q["ohne"] for v in (q["c"] - q["w"] / 2, q["c"] + q["w"] / 2)})
        zt = max(z for _, z in oben)
        for a, c in zip(cuts[:-1], cuts[1:]):
            m = (a + c) / 2
            hs = sorted([q for q in loecher if not q["ohne"] and abs(m - q["c"]) < q["w"] / 2], key=lambda q: q["u"])
            z = z0
            for q in hs:
                if q["u"] > z + .02:
                    wand_T(H, T, a, 0, z, c, t, q["u"])
                if not q["offen"]:
                    wand_T(H, T, a, t * .3, q["u"], c, t * .6, q["u"] + q["h"] + q["r"])
                z = q["u"] + q["h"] + q["r"] * (.6 if q["r"] else 0)
            if zt > z + .02:
                wand_T(H, T, a, 0, z, c, t, zt)
    return T


def u_form(c, w, u, h, r, br, n=16):
    """Umrahmung (links, Bogen, rechts) als Umriss."""
    a = bogen(c, w, u, h, r, n)[1:]
    if r > 0:
        R = (w * w / 4 + r * r) / (2 * r)
        k = (R + br)
        m = u + h + r - R
        ha = w / 2 + br
        t = math.asin(min(1, ha / k))
        o = [(c + ha, u)] + [(c + k * math.sin(t - 2 * t * i / n), m + k * math.cos(t - 2 * t * i / n)) for i in range(n + 1)] + [(c - ha, u)]
    else:
        o = [(c + w / 2 + br, u), (c + w / 2 + br, u + h + br), (c - w / 2 - br, u + h + br), (c - w / 2 - br, u)]
    return o + [(c - w / 2, u)] + a[::-1]


def rahmung(H, T, c, w, u, h, r=0.0, br=.28, vor=.09, mat="stein_hell", bank=True, stein=True):
    """Werkstein um ein Fenster: Gewände, Schlussstein, Fensterbank mit Konsolen."""
    def netz():
        q = Netz()
        extrude(q, u_form(0, w, 0, h, r, br), -.02, vor, mat, None, .02)
        if br > .2 and r == 0:
            extrude(q, u_form(0, w + br * 1.1, 0, h, 0, br * .45), vor - .01, vor + .045, mat, None, .015)
        if stein:
            zt = h + r
            extrude(q, [(-.13, zt - .12), (.13, zt - .12), (.21, zt + br + .14), (-.21, zt + br + .14)], 0, vor + .10, mat, None, .02)
        if bank:
            q.rbox((0, -.10, -.06), (w + br * 2 + .14, .34, .12), mat, .02, 2)
            for e in (-1, 1):
                extrude(q, [(e * (w / 2 + br * .5) - .09, -.36), (e * (w / 2 + br * .5) + .09, -.36), (e * (w / 2 + br * .5) + .11, -.12), (e * (w / 2 + br * .5) - .11, -.12)], 0, .18, mat, None, .025)
        return q
    H.viel(f"bau_rahmung_{round(w * 100)}_{round(h * 100)}_{round(r * 100)}_{mat}_{int(bank)}{int(stein)}", netz, np.asarray(T) @ at(c, 0, u))


def fenster(H, T, c, w, u, h, r=0.0, tief=.22, mat="lack_weiss", teilung=(2, 3), kaempfer=None, glas="glas_klar"):
    """Fenster in der Laibung: Rahmen, Flügel, Sprossen, Scheibe."""
    def rahmen():
        q = Netz()
        L = bogen(0, w, 0, h, r)
        extrude(q, L, -.05, .05, mat, None, .01, holes=[[(a, b) for a, b in inset(orient(L), .07)]])
        zt = lambda x: bogen_z(x, 0, w, 0, h, r) - .05
        k = kaempfer or (h if r else None)
        if k:
            q.rbox((0, 0, k), (w - .08, .11, .09), mat, .014, 1)
        for i in range(1, teilung[0]):
            x = -w / 2 + w * i / teilung[0]
            q.rbox((x, 0, zt(x) / 2), (.085, .10, zt(x)), mat, .014, 1)
        top = k or h
        for j in range(1, teilung[1]):
            q.rbox((0, 0, top * j / teilung[1]), (w - .10, .045, .032), mat, .006, 1)
        if teilung[0] > 1:
            for e in (-1, 1):
                q.rbox((e * .07, -.055, top * .45), (.02, .03, .12), "messing", .006, 1)
        return q
    key = f"{round(w * 100)}_{round(h * 100)}_{round(r * 100)}_{mat}_{teilung[0]}{teilung[1]}"
    M = np.asarray(T) @ at(c, tief, u)
    H.viel("bau_fenster_" + key, rahmen, M)
    H.viel(f"bau_scheibe_{round(w * 100)}_{round(h * 100)}_{round(r * 100)}_{glas}", lambda: Netz().flat([(a, 0, b) for a, b in inset(orient(bogen(0, w, 0, h, r)), .05)], glas, n=(0, -1, 0)), M)


def gesims(b, p0, p1, z, prof, mat, enden=0.0):
    """Zieht ein Profil [(Ausladung, Höhe)] entlang der Wand; außen rechts der Laufrichtung. enden: Verlängerung an den Ecken."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    p0, p1 = p0 - d * enden, p1 + d * enden
    L = float(np.linalg.norm(p1 - p0))
    # lokal: Umriss (u, v) in xz, Dicke entlang -y -> Lauf entlang d, u -> nach außen
    c, s = d
    M = np.array([[s, -c, 0, p0[0]], [-c, -s, 0, p0[1]], [0, 0, 1, z], [0, 0, 0, 1.0]])
    extrude(b, [(0, 0)] + [tuple(p) for p in prof] + [(0, prof[-1][1])], 0, L, mat, M, .006, 40)
    return L


KRANZ = [(.10, 0), (.12, .10), (.22, .16), (.26, .28), (.52, .34), (.55, .52), (.62, .60), (.66, .74)]
GURT = [(.08, 0), (.14, .05), (.16, .16), (.10, .22)]
SOCKEL = [(.14, 0), (.14, .62), (.08, .72)]


def zahnschnitt(H, p0, p1, z, mat="stein_hell", s=.34):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    rz = math.atan2(*(p1 - p0)[::-1])
    n = int(L / s)
    key = "bau_zahn_" + mat
    def netz():
        q = Netz()
        for i in range(10):
            q.rbox(((i + .5) * s, -.17, 0), (s * .55, .30, .17), mat, .012, 1)
        return q
    for i in range(0, n, 10):
        k = min(10, n - i)
        T = at(p0[0], p0[1], z, rz)
        if k == 10:
            H.viel(key, netz, T @ at((L - n * s) / 2 + i * s, 0, 0))
        else:
            for j in range(k):
                H.z("bauschmuck").add(Netz().rbox(((L - n * s) / 2 + (i + j + .5) * s, -.17, 0), (s * .55, .30, .17), mat, .012, 1), T)


def pilaster(b, T, x, w, z0, z1, vor=.16, mat="stein_hell"):
    T = np.asarray(T)
    q = Netz()
    q.rbox((x, -vor / 2, (z0 + z1) / 2), (w, vor, z1 - z0), mat, .015, 1)
    q.rbox((x, -vor / 2 - .02, z0 + .24), (w + .16, vor + .12, .48), mat, .03, 2)
    q.rbox((x, -vor / 2 - .02, z1 - .14), (w + .18, vor + .14, .28), mat, .04, 2)
    q.rbox((x, -vor / 2 - .01, z1 - .40), (w + .06, vor + .05, .08), mat, .02, 1)
    if w > .5:
        k = max(2, round(w / .16))
        for i in range(k):
            q.rbox((x - w / 2 + (i + .5) * w / k, -vor - .008, (z0 + z1) / 2 + .05), (w / k * .55, .03, z1 - z0 - 1.5), mat, .012, 2)
    b.add(q, T)


def eisengelaender(H, p0, p1, z, h=1.05, koll=True, lauf="messing"):
    """Schmiedeeisernes Geländer mit Ringen und Messingholm."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    rz = math.atan2(*(p1 - p0)[::-1])
    n = max(1, round(L / 1.2))
    def netz():
        q = Netz()
        for zz in (.10, h - .22, h - .06):
            q.rbox((.6, 0, zz), (1.2, .022, .018), "gusseisen", .004, 1)
        q.tube([(0, 0, h), (1.2, 0, h)], .028, lauf, 12, False)
        q.rbox((0, 0, h / 2), (.045, .045, h - .02), "gusseisen", .006, 1)
        for i in range(10):
            x = .06 + i * .12
            q.rbox((x, 0, (h - .12) / 2), (.014, .014, h - .32), "gusseisen", .002, 1)
        for i in range(8):
            x = .075 + i * .15
            q.tube([(x + .055 * math.cos(t), 0, h - .14 + .055 * math.sin(t)) for t in np.linspace(0, TAU, 13)], .007, "gusseisen", 5, False)
        for i in range(3):
            for s in (-1, 1):
                q.tube([(.24 + i * .36 + s * .055 * (1 + .2 * k) * math.sin(k * 1.1), 0, .42 + .05 * k * (1 if s > 0 else -1) * .6) for k in np.linspace(0, 4, 13)], .006, "gusseisen", 5, False)
        return q
    for i in range(n):
        H.viel("bau_gelaender", netz, at(p0[0] + (p1 - p0)[0] * i / n, p0[1] + (p1 - p0)[1] * i / n, z, rz) @ np.diag([L / n / 1.2, 1, 1, 1]))
    b = H.z("gelaender")
    for p in (p1,):
        b.rbox((p[0], p[1], z + h / 2), (.05, .05, h), "gusseisen", .006, 1)
    if koll:
        d = np.array([-(p1 - p0)[1], (p1 - p0)[0]]) / L * .04
        H.wand(min(p0[0], p1[0]) - abs(d[0]), min(p0[1], p1[1]) - abs(d[1]), z, max(p0[0], p1[0]) + abs(d[0]), max(p0[1], p1[1]) + abs(d[1]), z + 1.15)


def boden(b, x0, y0, x1, y1, z, mat, einlagen=(), loecher=()):
    """Boden aus einem Stück, Einlagen [(Umriss, Material)] bündig eingesetzt."""
    R = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    b.flat(R, mat, [[(x, y, z) for x, y in p] for p, _ in einlagen] + [[(x, y, z) for x, y in p] for p in loecher], n=(0, 0, 1))
    for p, m in einlagen:
        b.flat([(x, y, z) for x, y in p], m, n=(0, 0, 1))


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def kugelleuchte(H, x, y, decke, unten=.9, e=1.0, r=7.0, gross=1.0):
    """Opalglaskugel am Messingstab."""
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (.09, 0), (.09, -.02), (.03, -.05), (.012, -.06), None, (.012, -.06), (.012, -unten + .20), (.05, -unten + .18), (.10, -unten + .13), (.10, -unten + .10)][::-1], "messing", 18, "z")
        q.revolve([(.0005, -unten - .20), (.09, -unten - .17), (.155, -unten - .09), (.175, -unten), (.15, -unten + .08), (.09, -unten + .125)], "opalglas", 22, "z")
        return q
    H.viel(f"kugel_{round(unten * 100)}", netz, at(x, y, decke) @ np.diag([gross, gross, gross, 1]))
    H.lampe(x, y, decke - (unten + .3) * gross, e, r)


def kronleuchter(H, x, y, decke, unten=3.0, arme=12, R=1.1, e=2.0, r=16):
    """Großer Messingleuchter mit zwei Kränzen aus Opalkugeln."""
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (.22, 0), (.22, -.04), (.10, -.12), (.02, -.16)][::-1], "messing", 24, "z")
        q.tube([(0, 0, -.14), (0, 0, -unten + .5)], .018, "messing", 10)
        q.revolve([(.0005, -unten - .42), (.05, -unten - .38), (.10, -unten - .25), (.06, -unten - .14), (.14, -unten), (.18, -unten + .12), (.08, -unten + .25), (.05, -unten + .40), (.10, -unten + .50), (.03, -unten + .58)], "messing", 24, "z")
        for ring, (n, rr, dz) in enumerate(((arme, R, 0.0), (arme // 2, R * .55, .48))):
            for i in range(n):
                a = TAU * (i + .5 * ring) / n
                c, s = math.cos(a), math.sin(a)
                z0 = -unten + dz
                q.tube([(k * rr * c, k * rr * s, z0 + zz) for k, zz in ((.08, .02), (.35, -.16), (.70, -.18), (.95, -.02), (1.0, .10))], .013, "messing", 7, False)
                q.revolve([(.0005, .09), (.05, .09), (.06, .12), (.04, .14)], "messing", 12, "z", (rr * c, rr * s, z0))
                q.revolve([(.04, .135), (.085, .18), (.105, .24), (.085, .30), (.03, .335), (.0005, .337)], "opalglas", 16, "z", (rr * c, rr * s, z0))
            q.tube([(rr * .985 * math.cos(t), rr * .985 * math.sin(t), -unten + dz - .02) for t in np.linspace(0, TAU, 49)], .014, "messing", 6, False)
        return q
    H.viel(f"bau_kronleuchter_{round(unten * 10)}_{round(R * 10)}", netz, at(x, y, decke))
    H.lampe(x, y, decke - unten - .6, e, r)


def lampe_wand(H, x, y, z, rz, e=.6, r=5.0):
    """Wandleuchte: Messingarm mit Opalglas."""
    def netz():
        q = Netz()
        q.revolve([(.0005, -.02), (.07, -.02), (.08, 0)], "messing", 20, "y")
        q.tube([(0, -.02, 0), (0, -.12, -.06), (0, -.20, -.02), (0, -.21, .05)], .012, "messing", 8)
        q.revolve([(.03, .05), (.05, .07), (.03, .09)], "messing", 14, "z", (0, -.21, 0))
        q.revolve([(.045, .085), (.10, .15), (.09, .25), (.05, .30), (.0005, .305)], "opalglas", 18, "z", (0, -.21, 0))
        return q
    H.viel("wandleuchte", netz, at(x, y, z, rz))
    p = at(x, y, z, rz) @ np.array([0, -.35, .1, 1])
    H.lampe(*p[:3], e, r, art="rund")


def bild(H, name, datei, x, y, z, rz, w, h, rahmen="schriftgold", br=.10):
    """Bild an der Wand (assets/bilder/<datei>.jpg), Rahmen im angegebenen Material."""
    T = at(x, y, z, rz)
    if rahmen:
        q = Netz()
        A = rrect(-w / 2 - br, -h / 2 - br, w / 2 + br, h / 2 + br, .001, 1)
        I = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        extrude(q, A, 0, .06, rahmen, None, .02, holes=[I])
        H.z("bilder").add(q, T)
    q = Netz()
    P = [(e * w / 2, 0, f * h / 2) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q.raw(P, [(0, -1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], "schirm")
    H.B.put(f"bild_{name}~{datei}", q, T @ at(0, -.02, 0), local=True)
