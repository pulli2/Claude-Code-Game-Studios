"""Die vier Flugzeuge: Maße, Lackierung, Zusammenbau. Aufruf über flugzeuge.py."""
import math

import bpy
import numpy as np

import flugkabine as fk
from flugkern import *  # noqa: F403
from flugzeuge import (Flaeche, HALF, Rumpf, door, fin_antenna, fuselage, gear, grow, mirror, nacelle, on_skin, pitot, propeller, pylon, side_loop, star, wheel)


def tz(r, deg, z):
    return (r.s_at(deg, z), math.radians(deg) * r.R)


def sz(r, s, z):
    return (s, r.v_at(s, z))


def airliner(L, R, zc, sc, tail, up, blunt=1.0):
    """Rumpf eines Verkehrsflugzeugs: runder Bug, zylindrischer Mittelteil, nach oben gezogenes Heck."""
    k = R * blunt
    n = lambda pts: [(s * k, z * R) for s, z in pts]
    a, e = L - tail, L
    T = lambda pts: [(a + (e - a) * s, z * R) for s, z in pts]
    top = n([(0, -.30), (.06, -.10), (.25, .07), (.6, .27), (1.0, .52), (1.5, .775), (2.1, .925), (2.8, .99), (3.5, 1)]) + T([(0, 1), (.35, .995), (.7, .93), (.92, .80), (1, .70)])
    bot = n([(0, -.30), (.06, -.50), (.25, -.66), (.7, -.82), (1.3, -.93), (2.2, -.99), (3.5, -1)]) + T([(0, -1), (.12, -.975), (.35, -.72), (.65, -.20), (.9, up - .10), (1, up)])
    wid = n([(0, 0), (.06, .215), (.25, .43), (.6, .64), (1.0, .79), (1.5, .905), (2.1, .97), (2.8, .996), (3.5, 1)]) + T([(0, 1), (.2, .975), (.45, .80), (.7, .52), (.9, .24), (1, .115)])
    mid = n([(0, -.30), (.25, -.26), (.8, -.12), (1.6, -.02), (3.5, 0)]) + T([(0, 0), (.35, .10), (.7, .40), (1, (.70 + up) / 2)])
    return Rumpf(L, R, zc, sc, top, bot, wid, mid)


def fairing(b, r, s0, s1, w, zt, zb, mat, holes=(), n=40, m=30, e=2.6):
    """Bauchverkleidung am Flügelansatz: flacher, breiter Körper unter dem Rumpf. Liefert die Hautfunktion (s, u in 0..1)."""
    def S(s, u):
        s, u = np.broadcast_arrays(np.asarray(s, float), np.asarray(u, float))
        t = np.clip((s - s0) / (s1 - s0), 1e-5, 1 - 1e-5)
        k = np.sin(np.pi * t ** .85) ** .55
        a = np.pi * u
        c, q = np.cos(a), np.sin(a)
        return np.stack([w * k * np.sign(c) * np.abs(c) ** (2 / e), r.sc - s, r.zc + zt - (zt - zb) * k * np.abs(q) ** (2 / e)], -1)
    us = s0 + (s1 - s0) * (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    b.skin(S, us, np.linspace(0, 1, m + 1), mat, holes, flip=True, near=.004)
    return S


def well(b, S, loop, depth, mat="flug_schacht", flip=True):
    """Schacht hinter einem Ausschnitt."""
    a = np.asarray(loop, float)
    P, N = surface(S, a[:, 0], a[:, 1], flip)
    if N[:, 2].mean() > 0:
        N = -N
    up = np.array([0, 0, 1.0])
    Q = P * np.array([1, 1, 0]) + up * (P[:, 2].max() + depth)
    g = np.stack([P, Q])
    t = Netz().grid(g, mat, cv=True)
    c = P.mean(0)
    b.grid(g, mat, cv=True, flip=bool(((c - P[0]) * np.concatenate(t.N)[0]).sum() < 0))
    b.flat([tuple(p) for p in Q], mat, n=(0, 0, -1))


def lids(B, name, S, loop, mat, axis_u, flip=True):
    """Klappe über einem Ausschnitt; Gelenk an der Kante mit kleinstem (axis_u=0) oder größtem (1) x-Betrag außen."""
    b = Netz()
    l = grow(loop, -.006)
    a = np.asarray(l)
    b.skin(S, np.linspace(a[:, 0].min(), a[:, 0].max(), 8), np.linspace(a[:, 1].min(), a[:, 1].max(), 6), mat, outline=[l], flip=flip, offset=0, near=.004)
    b.skin(S, np.linspace(a[:, 0].min(), a[:, 0].max(), 8), np.linspace(a[:, 1].min(), a[:, 1].max(), 6), "flug_schacht", outline=[l], flip=flip, offset=-.03, near=.004)
    b.N[-1] *= -1
    b.F[-1] = b.F[-1][:, ::-1]
    b.rim(S, l, 0, -.03, "flug_metall", flip=flip, out=True)
    u0, u1, v0, v1 = a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()          # Spanten auf der Innenseite
    for k in range(4):
        c = u0 + (u1 - u0) * (k + .5) / 4
        q = rrect(c - .022, v0 + .03, c + .022, v1 - .03, .004, 1)
        n0 = len(b.V)
        b.skin(S, np.array([c - .022, c + .022]), np.linspace(v0 + .03, v1 - .03, 6), "flug_schacht", outline=[q], flip=flip, offset=-.062, near=.0)
        b.N[-1] *= -1
        b.F[-1] = b.F[-1][:, ::-1]
        b.rim(S, q, -.03, -.062, "flug_metall", flip=flip, out=True)
    P = np.concatenate(b.V)
    x = P[:, 0].max() if axis_u else P[:, 0].min()
    q = P[np.abs(P[:, 0] - x) < .05]
    T = np.eye(4)                                                       # Gelenk entlang der Längsachse
    T[:3, 3] = (x, P[:, 1].mean(), q[:, 2].mean())
    B.put(name, b, T)


def light(b, p, col, r=.05, n=(0, 0, 1)):
    n = np.asarray(n, float)
    T = frame(p, np.cross(n, (0, 1.0, 0)) if abs(n[1]) < .9 else (1, 0, 0), n)
    b.add(Netz().revolve([(r * 1.25, 0), (r * 1.2, r * .25), None, (r * 1.05, r * .2), (r * .9, r * .62), (r * .5, r * .9), (.0005, r)], "x", 16, "z"), T)
    b.mats[b.mats.index("x")] = col
    return b


def wicks(b, F, hs, xs=1.0):
    for h in hs:
        p = F.p(h, .995, True)
        b.tube([p, p + np.array([0, -.16, .0])], .004, "flug_dunkel", 5)


def petals(n=5, a0=-.62, da=.31):
    """Fächer aus Tropfen über einem Punkt (Koralle)."""
    out = [[(.13 * math.cos(TAU * i / 24), -.62 + .13 * math.sin(TAU * i / 24)) for i in range(24)]]
    for i in range(n):
        a, l = a0 + da * i, 1.45 if i % 2 == 0 else 1.15
        q = []
        for t in np.linspace(0, TAU, 33)[:-1]:
            u = (1 - math.cos(t)) / 2
            x, y = .15 * math.sin(t) * u ** .8 * 1.35, .22 + (l - .22) * u
            q.append((x * math.cos(a) + y * math.sin(a), -.62 + y * math.cos(a) - x * math.sin(a)))
        out.append(q)
    return out


def breeze():
    """Drei geschwungene Windstreifen."""
    out = []
    for z, l, o in ((.52, 1.0, -.25), (.0, 1.35, 0), (-.52, 1.0, .22)):
        t = np.linspace(-1, 1, 22)
        up = [(o + x * l * .75, z + .26 * math.sin(x * 2.6) * .8 + .15 * (1 - x * x) ** .8) for x in t]
        lo = [(o + x * l * .75, z + .26 * math.sin(x * 2.6) * .8 - .15 * (1 - x * x) ** .8) for x in t[::-1][1:-1]]
        out.append(up + lo)
    return out


def emblem(b, F, cx, cz, size, mat, side, form=None):
    """Emblem auf der Seitenflosse; F ist die Flosse, Bildebene (s, z)."""
    ls = [dense([(cx + p[0] * size, cz + p[1] * size) for p in l], .3) for l in (form or star(.34, 1.0))]
    z0, z1 = F.a[0, 2], F.a[-1, 2]

    def S(s, z):
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float))
        out = []
        for a, c in zip(s.ravel(), z.ravel()):
            h = float(np.interp(c, F.a[:, 2], F.h))
            q = F.st(h)
            x = min(.995, max(.004, (a - q[1]) / q[3]))
            out.append(F.p(h, x, side > 0))
        return np.array(out).reshape(*s.shape, 3)
    a = np.concatenate([np.asarray(l) for l in ls])
    b.skin(S, np.linspace(a[:, 0].min() - .01, a[:, 0].max() + .01, 14), np.linspace(a[:, 1].min() - .01, a[:, 1].max() + .01, 14), mat, outline=ls, offset=.005, flip=side < 0)


def tail_and_wings(B, A, r, W, mirror_=True):
    """Tragflächen, Leitwerk und Ruder. W: Angaben; trägt Klappen mit Ausschlägen in A['ruder'] ein."""
    ru = {}
    b = Netz()
    for sg in (-1, 1):
        e = "l" if sg < 0 else "r"
        F = Flaeche(r.sc, W["fluegel"], .02, sg)
        h = lambda x: F.at_x(x)
        z = W["zonen"]                                                  # [(x0, x1, cut, Name oder None)]
        for i, (x0, x1, cut, nm) in enumerate(z):
            F.main(b, h(x0), h(x1), cut or 1.0, W.get("mat", "flug_fluegel"), cap=(True, True), cut_lo=(cut - .03) if cut else None)
            if nm:
                q, T = F.flap(h(x0), h(x1), cut, W.get("mat", "flug_fluegel"))
                n = f"{nm}_{e}"
                B.put(n, q, T)
                ru[n] = nm.rstrip("0123456789")
        if W.get("fingerlet"):
            F2 = Flaeche(r.sc, W["fingerlet"], .0, sg)
            F2.main(b, 0, 1, 1.0, W.get("fl_mat", "flug_navy"), nose=W.get("fl_mat", "flug_navy"))
        # Störklappen: dünne Platten auf der Oberseite
        for i, (x0, x1, c0, c1) in enumerate(W.get("spoiler", [])):
            q = Netz()
            g = np.array([[F.p(t, x, True, .004) for t in np.linspace(h(x0) + .001, h(x1) - .001, 5)] for x in np.linspace(c0, c1, 5)])
            t = Netz().grid(g, "x")
            fl = bool(np.concatenate(t.N)[0][2] < 0)
            q.grid(g, "flug_fluegel", flip=fl)
            q.grid(g - np.array([0, 0, .035]), "flug_schacht", flip=not fl)
            ring = [tuple(p) for p in list(g[0]) + list(g[1:-1, -1]) + list(g[-1][::-1]) + list(g[1:-1, 0][::-1])]
            a = np.array(ring)
            G = np.stack([a, a - np.array([0, 0, .035])])
            tt = Netz().grid(G, "x", cv=True)
            q.grid(G, "flug_metall", cv=True, flip=bool(((a[0] - a.mean(0)) * np.concatenate(tt.N)[0]).sum() < 0))
            p, w = (g[0, 0], g[0, -1]) if sg > 0 else (g[0, -1], g[0, 0])
            T = frame(p, w - p, (0, 0, 1))
            B.put(f"stoer{i}_{e}", q, T)
            ru[f"stoer{i}_{e}"] = "stoer"
        for x, ln, wd in W.get("schienen", []):                         # Verkleidungen der Klappenschienen
            hh = h(x)
            c = F.st(hh)[3]
            q0 = F.p(hh, .60, False)
            rings = []
            for t in np.linspace(0, 1, 13):
                k = math.sin(math.pi * min(1, t * .96 + .02)) ** .6
                y = q0[1] + .10 * ln - t * ln
                zz = F.p(hh, min(.99, .60 + (q0[1] - y) / c), False)[2] if y > q0[1] - .38 * c else F.p(hh, .99, False)[2]
                rings.append([(q0[0] + wd * k * math.cos(TAU * i / 16), y, zz - .10 * k * ln * .35 + wd * 1.5 * k * math.sin(TAU * i / 16)) for i in range(16)])
            b.loft(rings, "flug_fluegel")
        tip = F.p(h(W["licht_x"]), .12, True)
        light(b, F.p(h(W["licht_x"]), .02, True) + np.array([sg * .02, .02, -.02]), "licht_rot" if sg < 0 else "licht_gruen", .055, (sg * .7, .7, 0))
        light(b, F.p(h(W["licht_x"]), .97, True) + np.array([sg * .02, 0, 0]), "licht_weiss", .04, (sg * .4, -.9, 0))
        A["lichter"][f"nav_{e}"] = [round(float(v), 3) for v in tip]
        wicks(b, F, [h(x) for x in np.linspace(W["licht_x"] * .72, W["licht_x"] * .97, 6)])
        # Höhenleitwerk
        H = Flaeche(r.sc, W["hoehe"], -.008, sg)
        c = W["hoehe_cut"]
        x0, x1 = W["hoehe"][0][0], W["hoehe"][-1][0]
        k = W.get("hoehe_innen", .08)
        H.main(b, 0, k, 1.0, W["leitwerk"])
        H.main(b, k, .96, c, W["leitwerk"], cut_lo=c)
        H.main(b, .96, 1, 1.0, W["leitwerk"])
        q, T = H.flap(k, .96, c, W["leitwerk"])
        B.put(f"hoehenruder_{e}", q, T)
        ru[f"hoehenruder_{e}"] = "hoehenruder"
        wicks(b, H, np.linspace(.5, .94, 4))
    # Seitenleitwerk
    V = Flaeche(r.sc, W["seite"], .0, 1)
    c = W["seite_cut"]
    m = W["flosse_mat"]
    k0, k1 = W.get("seite_ruder", (.10, .96))
    V.main(b, 0, k0, 1.0, m, nose=m, cap=(False, True))
    V.main(b, k0, k1, c, m, nose="flug_metall", cut_lo=c)
    V.main(b, k1, 1, 1.0, m, nose="flug_metall")
    q, T = V.flap(k0, k1, c, m)
    B.put("seitenruder", q, T)
    ru["seitenruder"] = "seitenruder"
    wicks(b, V, np.linspace(.6, .94, 4))
    for sg in (-1, 1):
        if W.get("emblem"):
            emblem(b, V, *W["emblem"], sg, W.get("form"))
    B.put("tragwerk", b)
    A["ruder"] = ru
    A["fluegel_z"] = W["fluegel"][0][2]
    return b


def small_parts(B, A, r, extra):
    """Antennen, Sonden, Lichter, Wischer, Entlüftung."""
    b = Netz()
    vm = math.pi * r.R
    for s, v, h, c in extra.get("antennen", []):
        b.add(fin_antenna(h, c), on_skin(r, s, v * r.R))
    for s, z in extra.get("sonden", []):
        for sg in (-1, 1):
            T = on_skin(r, s, sg * r.v_at(s, z))
            P = T[:3, 3]
            n = T[:3, 2]
            b.add(pitot(), _side(P, n))
    for s, v in extra.get("blitz", []):
        T = on_skin(r, s, v * r.R)
        light(b, T[:3, 3], "licht_rot", .075, T[:3, 2])
    for s0, v0, s1, v1 in extra.get("wischer", []):
        for sg in (-1, 1):
            pts = []
            for t in np.linspace(0, 1, 7):
                P, N = surface(r.S, np.array([s0 + (s1 - s0) * t]), np.array([sg * (v0 + (v1 - v0) * t) * r.R]))
                pts.append(P[0] + N[0] * (.022 + .012 * math.sin(math.pi * t)))
            b.tube(pts, [.012, .010, .009, .008, .008, .007, .006], "cockpit_schwarz", 7)
            P, N = surface(r.S, np.array([s0]), np.array([sg * v0 * r.R]))
            b.tube([P[0], P[0] + N[0] * .035], .022, "cockpit_schwarz", 10)
    B.put("anbauteile", b)


def _side(P, n):
    """Lage eines seitlichen Anbauteils: x zeigt nach außen, y nach vorn."""
    n = np.array([n[0], n[1] * .0, n[2]])
    n /= np.linalg.norm(n)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = n, (0, 1, 0), np.cross(n, (0, 1, 0)), P
    return T


def legs(B, A, r, G):
    """Fahrwerk: G = [(Name, Winkel für gear(), Einfahrachse, Einfahrwinkel)]."""
    A["fahrwerk"] = []
    for g in G:
        leg, wh = gear(**g["g"])
        T = at(g["g"]["x"], g["g"]["y"], g["g"]["zt"])
        o = B.put("bein_" + g["name"], leg, T)
        w = wheel(g["g"]["r"], g["g"]["w"])
        for i, c in enumerate(wh):
            B.put(f"rad_{g['name']}_{i}", w, at(*c), parent=o, local=True)
        m = np.mean([c for c in wh], 0)
        A["fahrwerk"].append(dict(name=g["name"], x=round(float(m[0]), 3), y=round(float(m[1]), 3), r=g["g"]["r"], achse=g["achse"], grad=g["grad"], bug=g["name"] == "bug", reihen=g["g"]["rows"]))


def seats(A, kind, rows, xs, r, pitch, zf, s0, skip=()):
    for i in range(rows):
        if i in skip:
            continue
        for x in xs:
            A["sitze"].append([kind, round(x, 3), round(r.sc - (s0 + i * pitch), 3), round(zf, 3)])


def finish(B, A, r):
    A["boden_z"] = round(r.zc + A["boden"], 3)
    A["sc"], A["zc"], A["R"], A["L"] = r.sc, r.zc, r.R, r.L
    for d in A["tueren"]:
        d["y0"], d["y1"] = round(r.sc - d["s1"], 3), round(r.sc - d["s0"], 3)
        d["x"] = round(d["seite"] * float(abs(r.S(np.array([(d["s0"] + d["s1"]) / 2]), np.array([r.v_at((d["s0"] + d["s1"]) / 2, A["boden"] + .9)]))[0, 0])), 3)
        d.pop("loop", None)
    A["breite"] = [[round(s, 2), round(fk.half_width(r, s, A["boden"] + .3, A["kabine"]["d"]), 3)] for s in np.arange(A["kabine"]["s0"], A["kabine"]["s1"] + .01, 1.0)]
    for k in ("scheiben", "maske", "fenster_s", "bauchloch", "klappen"):
        A.pop(k, None)
    return B, A


def screens(r, z0, z1, a, b, c, side=(.60, .55), ends=.9):
    """Cockpitscheiben rechts: Frontscheibe und zwei Seitenscheiben. a, b, c: Winkel der Säulen."""
    f = [tz(r, a, z0), tz(r, a, z1), tz(r, b - 5, z1), tz(r, b, z0)]
    s2 = f[3][0] + side[0]
    g = [tz(r, b + 3.2, z0), tz(r, b - 1.6, z1), sz(r, f[2][0] + side[0] * .92, z1 - .05), sz(r, s2 + .02, z0 + .01)]
    s3 = s2 + .07
    h = [sz(r, s3 + .02, z0 + .01), sz(r, f[2][0] + side[0] * .92 + .07, z1 - .055), sz(r, f[2][0] + side[0] * .92 + side[1] * .80, z1 - .13), sz(r, s3 + side[1], z0 + .10)]
    return [f, g, h]


# ---- Lackierungen -------------------------------------------------------------------------------------------------------
def gross():
    """Langstreckenflugzeug: 62,5 m, vier Triebwerke, zwei Gänge."""
    L, R = 62.5, 2.82
    r = airliner(L, R, 5.35, 29.4, 19.5, .42, .98)
    fl = -.55
    win = [6.9 + i * .53 for i in range(81)]
    A = dict(name="gross", titel="Lumière L-600", boden=fl, step=.8, seg=100, fenster=(.27, .39, 1.02), fenster_s=win, lichter={}, sitze=[], fenster_ab=0)
    A["tueren"] = [dict(name="L1", seite=-1, s0=5.55, s1=6.62, h=1.93, r=.18), dict(name="R1", seite=1, s0=5.55, s1=6.62, h=1.93, r=.18),
                   dict(name="L2", seite=-1, s0=18.0, s1=19.07, h=1.93, r=.18), dict(name="R2", seite=1, s0=18.0, s1=19.07, h=1.93, r=.18),
                   dict(name="L3", seite=-1, s0=46.3, s1=47.37, h=1.93, r=.18), dict(name="R3", seite=1, s0=46.3, s1=47.37, h=1.93, r=.18)]
    A["klappen"] = [(9.6, 12.4, -2.25, -.72, 1), (38.4, 41.2, -2.25, -.72, 1), (43.2, 44.2, -2.05, -.95, 1)]
    A["scheiben"] = screens(r, .70, 1.36, 1.6, 33, 0, (.72, .62))
    A["maske"] = [(r.s_at(0.5, .56), -.01), (r.s_at(.5, 1.50), -.01), (A["scheiben"][2][2][0] + .10, r.v_at(A["scheiben"][2][2][0], 1.42)), (A["scheiben"][2][3][0] + .34, r.v_at(A["scheiben"][2][3][0] + .2, .86)), (A["scheiben"][2][0][0], r.v_at(A["scheiben"][2][0][0], .56)), (r.s_at(30, .56), math.radians(30) * R)]
    C = dict(grund="flug_weiss", bauch="flug_grau", bauch_winkel=128, maske="flug_dunkel", schwung=[(44.6, 57.5, 1.3, "flug_gold"), (45.5, 58.2, 1.3, "flug_navy")],
             schrift=[dict(txt="LUMIÈRE", font="Cinzel", h=1.75, s=9.2, z=1.62, mat="flug_navy", sp=.22), dict(txt="F-LUMA", font="BebasNeue", h=.52, s=42.2, z=-1.35, mat="flug_navy", sp=.03)])
    v = math.pi * R
    nl = (4.75, 7.85, .52)
    A["bauchloch"] = [rrect(nl[0], v - nl[2], nl[1], v + 1, .001, 1), rrect(nl[0], -v - 1, nl[1], -v + nl[2], .001, 1)]
    B = Baum("gross")
    A["kabine"] = dict(d=.115, s0=5.0, s1=49.0, gang=[(-1.33, -.63), (.63, 1.33)], fach=True, fachlaenge=1.06, nass=[(5.05, 7.6), (17.2, 19.9), (45.3, 48.98)], zonen=[
        dict(s0=8.2, s1=17.2, decke=[(0, .62, 2.30), (-1.28, .42, 2.24), (1.28, .42, 2.24)], faecher=[(2.46, 1.55, 1.60, 2.02, 1, 2.34), (2.46, 1.55, 1.60, 2.02, -1, 2.34)]),
        dict(s0=20.0, s1=45.2, decke=[(-1.02, .36, 2.27), (1.02, .36, 2.27)], faecher=[(2.46, 1.55, 1.60, 2.02, 1, 2.34), (2.46, 1.55, 1.60, 2.02, -1, 2.34), (.0, .60, 1.66, 2.04, 1), (.0, .60, 1.66, 2.04, -1)])])
    A["waende"] = [dict(s=5.0, tuer=(-.36, .36, 1.92), mat="cockpit_grau", mat2="kabine_wand", blatt=True), dict(s=49.0, tuer=None)]
    wins, panes = fuselage(B, A, r, C)
    for i, d in enumerate(A["tueren"]):
        door(B, r, d, i, C, _livery_regions(r, C, d))
    b = Netz()
    W = dict(fluegel=[(1.7, 19.0, 3.92, 13.4, .145, 5, 3.0), (2.8, 19.8, 3.98, 12.6, .14, 5, 2.8), (9.6, 24.5, 4.62, 8.1, .118, 5.5, 1.2), (19.0, 30.8, 5.62, 5.35, .108, 6.0, -.4), (28.4, 37.05, 6.68, 2.75, .10, 7, -2),
                      (29.1, 37.75, 6.80, 2.35, .10, 20, -2), (29.6, 38.45, 7.08, 1.95, .10, 45, -1.5), (29.95, 39.3, 7.6, 1.55, .10, 65, -1), (30.35, 40.6, 8.7, .85, .10, 74, 0)],
             zonen=[(1.7, 2.9, None, None), (2.9, 8.3, .74, "klappe1"), (8.3, 10.2, None, None), (10.2, 20.6, .73, "klappe2"), (20.6, 21.0, None, None), (21.0, 27.6, .74, "querruder"), (27.6, 30.35, None, None)],
             spoiler=[(4.0, 8.0, .60, .72), (10.6, 13.0, .585, .705), (13.1, 15.5, .585, .705), (15.6, 18.0, .585, .705), (18.1, 20.4, .585, .705)], schienen=[(5.4, 3.6, .20), (12.6, 3.0, .17), (16.6, 2.6, .15), (20.8, 2.2, .13)], licht_x=28.6,
             hoehe=[(.2, 53.2, 6.75, 6.2, .11, 6, 0), (1.0, 53.9, 6.82, 5.7, .11, 6, 0), (10.1, 60.1, 7.75, 2.2, .10, 6, 0)], hoehe_cut=.70, hoehe_innen=.12, leitwerk="flug_fluegel",
             seite=[(0, 46.8, 7.93, 11.0, .09, 90, 0), (0, 49.2, 8.6, 8.9, .10, 90, 0), (0, 57.7, 17.1, 3.4, .10, 90, 0)], seite_cut=.70, seite_ruder=(.13, .955), flosse_mat="flug_navy", emblem=(55.3, 12.6, 1.95, "flug_gold"))
    tail_and_wings(B, A, r, W)
    # Bauchverkleidung mit Hauptfahrwerksschacht
    f = Netz()
    hl = [rrect(29.8, .185, 33.0, .455, .04, 3), rrect(29.8, .545, 33.0, .815, .04, 3)]
    S = fairing(f, r, 15.6, 38.4, 3.02, -1.15, -3.24, "flug_grau", hl)
    for l in hl:
        well(f, S, l, .55)
    for l, q in ((hl[0], 1), (hl[1], 0)):
        lids(B, f"schacht_{'r' if q else 'l'}", S, l, "flug_grau", 1 - q)
    well(f, r.S, [(nl[0], v - nl[2]), (nl[1], v - nl[2]), (nl[1], v + nl[2]), (nl[0], v + nl[2])], .95, flip=False)
    B.put("verkleidung", f)
    for sg, n in ((1, "r"), (-1, "l")):
        l = rrect(nl[0], v - nl[2], nl[1], v - .002, .001, 1) if sg > 0 else rrect(nl[0], -v + .002, nl[1], -v + nl[2], .001, 1)
        lids(B, f"bugklappe_{n}", r.S, l, C["bauch"], sg > 0, flip=False)
    # Triebwerke
    A["triebwerke"] = []
    p = Netz()
    fest, dreh = nacelle(1.22, "flug_navy")
    F = {sg: Flaeche(r.sc, W["fluegel"], .02, sg) for sg in (-1, 1)}
    for i, (x, sg, ds, dz) in enumerate(((19.0, -1, 3.35, -1.92), (9.55, -1, 3.75, -2.02), (9.55, 1, 3.75, -2.02), (19.0, 1, 3.35, -1.92))):
        q = F[sg].st(F[sg].at_x(x))
        T = at(sg * x, r.sc - (q[1] - ds), q[2] + dz, 0, math.radians(1.5))
        p.add(fest, T)
        B.put(f"dreh_{i}", dreh, T, local=True)
        p.add(pylon(lambda h, xx: F[sg].p(F[sg].at_x(x), .3, False), x, None, (T[1, 3] - 1.7, r.sc - q[1] - .05), (T[1, 3] - 4.7, r.sc - q[1] - .55 * q[3]), T[2, 3] + 1.05, .52, "flug_grau", sg))
        A["triebwerke"].append([round(float(v), 3) for v in T[:3, 3]] + [1.22])
    B.put("gondeln", p)
    A["schub"] = dict(n=4)
    legs(B, A, r, [dict(name="bug", g=dict(x=0, y=r.sc - 7.35, zt=3.05, r=.53, w=.38, cols=2, rows=1, k=1.15, lamps=True, scissor=1, brace=(0, r.sc - 6.2, 3.1)), achse="x", grad=98),
                   dict(name="links", g=dict(x=-5.35, y=r.sc - 31.1, zt=4.1, r=.68, w=.46, cols=2, rows=2, k=1.7, brace=(-2.9, r.sc - 31.1, 3.3), gap=1.05), achse="y", grad=-84),
                   dict(name="rechts", g=dict(x=5.35, y=r.sc - 31.1, zt=4.1, r=.68, w=.46, cols=2, rows=2, k=1.7, brace=(2.9, r.sc - 31.1, 3.3), gap=1.05), achse="y", grad=84)])
    small_parts(B, A, r, dict(antennen=[(12, 0, .42, .5), (24, 0, .42, .5), (21, math.pi, .36, .42), (41, math.pi, .36, .42)], sonden=[(3.3, -.5), (3.55, -.75)], blitz=[(26, 0)], wischer=[(A["scheiben"][0][0][0] - .10, .20, A["scheiben"][0][0][0] + .55, .06)]))
    zf = r.zc + fl
    fk.cabin(B, A, r, wins, panes, A)
    A["cockpit"] = dict(s_auge=r.s_at(12, .90) + .98, boden=fl + .28, xp=.60, hw=1.18, art="stick", s0=.62, s1=5.0, schirm=(.235, .235), decke=(.36, 1.86, .62, .74, .98), auge=1.17, d=.075, pult=.70)
    fk.cockpit(B, A, r, panes, A)
    # Einrichtung
    seats(A, "sitz_business", 7, (-1.80, 1.80), r, 1.30, zf, 8.9)
    seats(A, "sitz_business", 7, (0,), r, 1.30, zf, 8.9)
    seats(A, "sitz_eco_blau", 30, [-2.07, -1.59, 1.59, 2.07], r, .82, zf, 20.75)
    seats(A, "sitz_eco_blau", 30, [-.245, .245], r, .82, zf, 20.75)
    y = lambda s: r.sc - s
    xa = min(fk.half_width(r, 6.86, zf - r.zc + h, .16) for h in (.02, 1.93))      # Toiletten außen neben den Gängen
    fk.lavatory(B, 0, 1.38, xa, y(8.02), y(6.86), zf, 1.93, "x-")
    fk.lavatory(B, 1, -xa, -1.38, y(8.02), y(6.86), zf, 1.93, "x+")
    print("Toilette außen", round(xa, 2))
    fk.galley(B, "kueche_0", -.62, .62, y(8.05), zf, 2.13, 1, .66)
    fk.galley(B, "kueche_1", -.60, .60, y(17.25), zf, 2.13, -1, .66)
    fk.galley(B, "kueche_2", -.60, .60, y(19.95), zf, 2.13, 1, .66)
    fk.lavatory(B, 3, -.60, .60, y(46.35), y(45.25), zf, 2.13, "x-")
    fk.galley(B, "kueche_3", -1.5, 1.5, y(48.9), zf, 2.13, 1, .66)
    A["wagen"] = [[-.98, y(47.9), zf], [.35, y(16.0) - 1.9, zf]]
    A["blicke"] = dict(kabine=(1.0, 21.6, 1.62, .2, 40, 1.0), business=(1.0, 9.0, 1.62, -1.0, 16.5, .9), sitzplatz=(1.95, 27.4, 1.16, 2.35, 25.0, 1.0), tuer=(.9, 8.0, 1.62, -2.4, 5.9, 1.0), kueche=(1.1, 45.7, 1.62, -.6, 48.8, 1.1))
    A["flug"] = dict(masse=235000, S=365, b=60.5, c=6.9, schub=4 * 152000, prop=False, cd0=.0195, e=.80, clmax=1.45, clmax_kl=2.55, vr=74, vapp=76, vmax=180, hoehe_max=3500)
    return finish(B, A, r)


def mask(r, sch, z0, z1, back=.34):
    """Dunkle Umrandung der Cockpitscheiben."""
    q = sch[2]
    return [(r.s_at(.5, z0 - .12), -.01), (r.s_at(.5, z1 + .10), -.01), (q[2][0] + .08, r.v_at(q[2][0], z1 + .05)), (q[3][0] + back, r.v_at(q[3][0] + back * .6, z0 + .14)), (q[0][0], r.v_at(q[0][0], z0 - .12)), (r.s_at(30, z0 - .12), math.radians(30) * r.R)]


def nose_doors(B, f, A, r, s0, s1, w, depth, mat):
    """Bugfahrwerksschacht mit zwei Klappen; der Ausschnitt muss vorher in A['bauchloch'] stehen."""
    v = math.pi * r.R
    well(f, r.S, [(s0, v - w), (s1, v - w), (s1, v + w), (s0, v + w)], depth, flip=False)
    for sg, n in ((1, "r"), (-1, "l")):
        l = rrect(s0, v - w, s1, v - .002, .035, 4) if sg > 0 else rrect(s0, -v + .002, s1, -v + w, .035, 4)
        lids(B, f"bugklappe_{n}", r.S, l, mat, sg > 0, flip=False)


def belly_holes(r, s0, s1, w):
    v = math.pi * r.R
    return [rrect(s0, v - w, s1, v + 1, .001, 1), rrect(s0, -v - 1, s1, -v + w, .001, 1)]


def turboprop(paint):
    """Gondel eines Propellertriebwerks am Hochdecker; Ursprung Propellernabe, y nach vorn."""
    b = Netz()
    rows = []
    for s, w, h, dz in ((.10, .30, .31, 0), (.16, .335, .345, 0), (.40, .40, .42, -.02), (.9, .455, .50, -.05), (1.6, .485, .55, -.07), (2.6, .485, .56, -.06), (3.6, .43, .50, .02), (4.5, .30, .36, .13), (5.2, .14, .19, .22), (5.6, .02, .04, .26)):
        rows.append([(w * np.sign(math.cos(a)) * abs(math.cos(a)) ** .85, -s, dz + h * np.sign(math.sin(a)) * abs(math.sin(a)) ** .85) for a in np.linspace(0, TAU, 41)[:-1]])
    b.loft(rows, paint, True, True, "flug_spalt")
    rows = [[(w * math.cos(a), -s, z + h * math.sin(a)) for a in np.linspace(0, TAU, 29)[:-1]] for s, w, h, z in ((.30, .20, .085, -.45), (.34, .225, .105, -.45), (.8, .235, .13, -.47), (1.6, .20, .12, -.52), (2.4, .10, .05, -.53))]
    b.loft(rows, paint, False, True)
    b.loft([rows[0], [(p[0] * .86, -.42, -.45 + (p[2] + .45) * .80) for p in rows[0]]], "flug_chrom", False, True, "flug_spalt")
    for sg in (-1, 1):                                                  # Abgasrohr und Trennfuge
        b.tube([(sg * .40, -1.9, .12), (sg * .50, -2.1, .14), (sg * .56, -2.45, .15)], [.10, .11, .105], "flug_heiss", 18, False)
        b.tube([(sg * .56, -2.44, .15), (sg * .50, -2.15, .14)], [.095, .09], "flug_spalt", 18)
    return b


def spat(r, w):
    """Radverkleidung in Tropfenform; Ursprung Radmitte."""
    rows = []
    for t in np.linspace(0, 1, 15):
        k = max(.03, (math.sin(math.pi * min(1, t * .985 + .01) ** .62)) ** .62)
        y = r * 1.5 - t * r * 4.0
        rows.append([(w * k * math.cos(a), y, r * .22 + r * (.98 if math.sin(a) > 0 else .72) * k * math.sin(a) + r * .16 * t) for a in np.linspace(0, TAU, 29)[:-1]])
    return Netz().loft(rows, "flug_creme", True, True)


def mittel():
    """Mittelstreckenjet: 37,6 m, zwei Triebwerke, ein Gang."""
    L, R = 37.6, 1.975
    r = airliner(L, R, 3.85, 17.0, 13.5, .45)
    fl = -.45
    A = dict(name="mittel", titel="Corail C-200", boden=fl, step=.6, seg=92, fenster=(.25, .36, 1.02), fenster_s=[5.9 + i * .52 for i in range(47)], lichter={}, sitze=[], fenster_ab=0)
    A["tueren"] = [dict(name="L1", seite=-1, s0=4.15, s1=5.05, h=1.88, r=.16), dict(name="R1", seite=1, s0=4.15, s1=5.05, h=1.88, r=.16),
                   dict(name="L2", seite=-1, s0=28.7, s1=29.55, h=1.88, r=.16), dict(name="R2", seite=1, s0=28.7, s1=29.55, h=1.88, r=.16)]
    A["klappen"] = [(7.6, 9.6, -1.62, -.60, 1), (24.2, 26.0, -1.60, -.60, 1)]
    A["scheiben"] = screens(r, .54, 1.02, 1.8, 34, 0, (.62, .50))
    A["maske"] = mask(r, A["scheiben"], .54, 1.02)
    C = dict(grund="flug_weiss", bauch="flug_grau", bauch_winkel=132, maske="flug_dunkel", schwung=[(25.2, 34.6, 1.5, "flug_sand"), (26.3, 35.4, 1.5, "flug_koralle")],
             schrift=[dict(txt="Corail", font="Pacifico", h=1.75, s=6.6, z=.98, mat="flug_koralle", sp=.0), dict(txt="F-CRAL", font="BebasNeue", h=.40, s=23.0, z=-.98, mat="flug_koralle", sp=.03)])
    nl = (3.55, 5.95, .40)
    A["bauchloch"] = belly_holes(r, *nl)
    B = Baum("mittel")
    bins = [(1.50, .80, 1.55, 1.92, 1, 1.20), (1.50, .80, 1.55, 1.92, -1, 1.20)]
    A["kabine"] = dict(d=.10, s0=3.95, s1=30.9, gang=[(-.36, .36)], fach=True, fachlaenge=1.0, nass=[(3.98, 5.9), (27.9, 30.88)], zonen=[dict(s0=6.0, s1=27.9, decke=[(0, .60, 2.17)], faecher=bins)])
    A["waende"] = [dict(s=3.95, tuer=(-.34, .34, 1.86), mat="cockpit_grau", mat2="kabine_wand", blatt=True), dict(s=30.9, tuer=None)]
    wins, panes = fuselage(B, A, r, C)
    for i, d in enumerate(A["tueren"]):
        door(B, r, d, i, C, _livery_regions(r, C, d))
    W = dict(fluegel=[(1.25, 12.0, 2.72, 6.7, .145, 5, 2.5), (2.0, 12.45, 2.78, 6.25, .14, 5, 2.4), (6.2, 14.75, 3.15, 4.0, .118, 5, .8), (16.4, 20.1, 4.08, 1.72, .105, 6, -1.5), (16.9, 20.4, 4.20, 1.55, .10, 25, -1.5), (17.25, 20.85, 4.50, 1.3, .10, 52, -1), (17.55, 21.5, 5.2, 1.0, .10, 70, -.5), (17.95, 22.7, 6.55, .55, .10, 76, 0)],
             zonen=[(1.25, 2.2, None, None), (2.2, 6.0, .73, "klappe1"), (6.0, 6.4, None, None), (6.4, 11.9, .72, "klappe2"), (11.9, 12.2, None, None), (12.2, 15.8, .74, "querruder"), (15.8, 17.95, None, None)],
             spoiler=[(2.9, 5.8, .58, .70), (6.6, 8.3, .57, .69), (8.4, 10.1, .57, .69), (10.2, 11.8, .57, .69)], schienen=[(4.3, 2.4, .14), (7.6, 2.0, .12), (10.6, 1.7, .10)], licht_x=16.5,
             hoehe=[(.2, 31.3, 4.62, 3.95, .10, 6, 0), (6.35, 35.2, 5.28, 1.35, .10, 6, 0)], hoehe_cut=.70, hoehe_innen=.13, leitwerk="flug_fluegel",
             seite=[(0, 26.9, 5.68, 8.6, .07, 90, 0), (0, 29.7, 6.5, 5.5, .10, 90, 0), (0, 34.3, 11.6, 2.1, .10, 90, 0)], seite_cut=.70, seite_ruder=(.14, .955), flosse_mat="flug_koralle", emblem=(33.35, 8.75, 1.05, "flug_weiss"), form=petals())
    tail_and_wings(B, A, r, W)
    f = Netz()
    hl = [rrect(17.1, .19, 19.3, .46, .04, 3), rrect(17.1, .54, 19.3, .81, .04, 3)]
    S = fairing(f, r, 10.4, 23.0, 2.12, -.72, -2.27, "flug_grau", hl)
    for l in hl:
        well(f, S, l, .5)
    for l, q in ((hl[0], 1), (hl[1], 0)):
        lids(B, f"schacht_{'r' if q else 'l'}", S, l, "flug_grau", 1 - q)
    nose_doors(B, f, A, r, *nl, .75, C["bauch"])
    B.put("verkleidung", f)
    A["triebwerke"] = []
    p = Netz()
    fest, dreh = nacelle(1.04, "flug_koralle")
    for i, sg in enumerate((-1, 1)):
        F = Flaeche(r.sc, W["fluegel"], .02, sg)
        x = 5.75
        q = F.st(F.at_x(x))
        T = at(sg * x, r.sc - (q[1] - 3.05), 1.80, 0, math.radians(1.5))
        p.add(fest, T)
        B.put(f"dreh_{i}", dreh, T, local=True)
        p.add(pylon(lambda h, xx, F=F: F.p(F.at_x(x), .3, False), x, None, (T[1, 3] - 1.45, r.sc - q[1] - .05), (T[1, 3] - 4.0, r.sc - q[1] - .55 * q[3]), T[2, 3] + .90, .44, "flug_grau", sg))
        A["triebwerke"].append([round(float(v), 3) for v in T[:3, 3]] + [1.04])
    B.put("gondeln", p)
    A["schub"] = dict(n=2)
    G = lambda n, sg: dict(name=n, g=dict(x=sg * 3.8, y=r.sc - 18.2, zt=2.72, r=.57, w=.40, cols=2, rows=1, k=1.15, brace=(sg * 2.2, r.sc - 18.2, 2.35), gap=.86), achse="y", grad=sg * 84)
    legs(B, A, r, [dict(name="bug", g=dict(x=0, y=r.sc - 5.5, zt=2.35, r=.38, w=.24, cols=2, rows=1, k=.85, lamps=True, scissor=1, brace=(0, r.sc - 4.6, 2.5)), achse="x", grad=98), G("links", -1), G("rechts", 1)])
    q = A["scheiben"][0][0][0]
    small_parts(B, A, r, dict(antennen=[(8, 0, .36, .42), (15, 0, .36, .42), (12.5, math.pi, .30, .36), (25, math.pi, .30, .36)], sonden=[(2.6, -.40), (2.8, -.62)], blitz=[(16, 0)], wischer=[(q - .09, .20, q + .42, .06)]))
    zf = r.zc + fl
    A["cockpit"] = dict(s_auge=r.s_at(12, .76) + .90, boden=-.40, xp=.52, hw=1.0, art="stick", s0=.45, s1=3.95, schirm=(.21, .21), decke=(.30, 1.70, .56, .62, .98), auge=1.17, d=.07, pult=.68)
    fk.cabin(B, A, r, wins, panes, A)
    fk.cockpit(B, A, r, panes, A)
    xs = [-1.56, -1.08, -.60, .60, 1.08, 1.56]
    seats(A, "sitz_eco_koralle", 26, xs, r, .82, zf, 6.95)
    y = lambda s: r.sc - s
    fk.lavatory(B, 0, -1.50, -.50, y(6.05), y(5.12), zf, 2.02, "x+")
    fk.galley(B, "kueche_0", .50, 1.55, y(6.05), zf, 2.02, 1, .62)
    fk.lavatory(B, 1, -1.50, -.48, y(28.62), y(27.72), zf, 2.02, "x+")
    fk.lavatory(B, 2, .48, 1.50, y(28.62), y(27.72), zf, 2.02, "x-")
    fk.galley(B, "kueche_1", -1.05, 1.05, y(30.8), zf, 2.02, 1, .62)
    A["wagen"] = [[0, y(20.2), zf]]
    A["blicke"] = dict(kabine=(0, 7.0, 1.62, 0, 26, 1.05), sitzplatz=(1.52, 13.4, 1.16, 1.8, 11.4, 1.0), tuer=(.2, 5.6, 1.62, -1.9, 4.3, 1.0), kueche=(0, 28.5, 1.62, .1, 30.8, 1.1))
    A["flug"] = dict(masse=64000, S=124, b=35.6, c=3.9, schub=2 * 121000, prop=False, cd0=.021, e=.80, clmax=1.45, clmax_kl=2.65, vr=70, vapp=69, vmax=170, hoehe_max=3500)
    return finish(B, A, r)


def regio():
    """Regionalflugzeug: 27,1 m, zwei Propellerturbinen, Hochdecker mit T-Leitwerk."""
    L, R = 27.1, 1.435
    r = airliner(L, R, 2.10, 12.0, 10.6, .52, 1.12)
    fl = -.75
    A = dict(name="regio", titel="Alizé R-50", boden=fl, step=.45, seg=80, fenster=(.27, .37, .98), fenster_s=[5.3 + i * .76 for i in range(18)], lichter={}, sitze=[], fenster_ab=0)
    A["tueren"] = [dict(name="L1", seite=-1, s0=3.45, s1=4.27, h=1.80, r=.13, art="treppe", grad=-129, stufen=6, abstand=.20), dict(name="R1", seite=1, s0=3.55, s1=4.20, h=1.40, r=.12)]
    A["klappen"] = [(17.0, 18.3, -.62, .55, 1), (5.0, 6.0, -1.05, -.45, 1)]
    A["scheiben"] = screens(r, .28, .74, 2.2, 38, 0, (.52, .42))
    C = dict(grund="flug_weiss", bauch="flug_gruen", bauch_winkel=128, schwung=[(15.6, 22.6, 1.4, "flug_limette"), (16.5, 23.3, 1.4, "flug_gruen")], tuerrand="flug_gruen",
             schrift=[dict(txt="ALIZÉ", font="BebasNeue", h=.92, s=5.0, z=.74, mat="flug_gruen", sp=.16), dict(txt="F-ALZE", font="BebasNeue", h=.30, s=14.6, z=-.52, mat="flug_gruen", sp=.02)])
    nl = (1.75, 3.25, .27)
    A["bauchloch"] = belly_holes(r, *nl)
    B = Baum("regio")
    bins = [(1.13, .60, 1.45, 1.71, 1, .97), (1.13, .60, 1.45, 1.71, -1, .97)]
    A["kabine"] = dict(d=.09, s0=3.1, s1=19.6, winkel=128, gang=[(-.25, .25)], fach=True, fachlaenge=.95, nass=[(3.12, 4.6), (17.4, 19.58)], zonen=[dict(s0=5.0, s1=17.2, decke=[(0, .44, 1.96)], faecher=bins)])
    A["waende"] = [dict(s=3.1, tuer=(-.30, .30, 1.72), mat="cockpit_grau", mat2="kabine_wand", blatt=True), dict(s=19.6, tuer=None)]
    wins, panes = fuselage(B, A, r, C)
    for i, d in enumerate(A["tueren"]):
        door(B, r, d, i, C, _livery_regions(r, C, d))
    W = dict(fluegel=[(0, 10.15, 3.70, 2.80, .18, 0, 2), (4.9, 10.15, 3.70, 2.80, .18, 0, 2), (13.1, 10.95, 3.92, 1.62, .14, 2, 0), (13.55, 11.15, 3.95, 1.25, .12, 6, 0)],
             zonen=[(0, 1.45, None, None), (1.45, 3.5, .74, "klappe1"), (3.5, 4.6, None, None), (4.6, 9.0, .74, "klappe2"), (9.0, 9.2, None, None), (9.2, 12.9, .74, "querruder"), (12.9, 13.55, None, None)],
             spoiler=[(6.4, 8.6, .60, .72)], schienen=[(2.4, 1.2, .07), (6.8, 1.1, .06)], licht_x=13.3,
             hoehe=[(0, 23.9, 7.42, 2.35, .11, 0, 0), (3.70, 24.8, 7.46, 1.35, .10, 0, 0)], hoehe_cut=.66, hoehe_innen=.05, leitwerk="flug_weiss",
             seite=[(0, 17.9, 3.44, 8.2, .06, 90, 0), (0, 20.9, 4.15, 5.0, .11, 90, 0), (0, 23.9, 7.40, 2.55, .12, 90, 0)], seite_cut=.68, seite_ruder=(.16, .93), flosse_mat="flug_gruen", emblem=(23.6, 5.55, .92, "flug_limette"), form=breeze())
    b = tail_and_wings(B, A, r, W)
    f = Netz()
    fairing(f, r, 8.9, 14.6, 1.12, .92, 1.80, "flug_weiss")
    q = f.N[-1]
    if q[:, 2].mean() < 0:                                              # Rückenverkleidung zeigt nach oben
        f.N[-1] = -q
        f.F[-1] = f.F[-1][:, ::-1]
    for sg in (-1, 1):                                                  # Fahrwerksgondeln am Rumpf
        rows = []
        for t in np.linspace(0, 1, 19):
            k = max(.02, math.sin(math.pi * min(1, t * .98 + .01) ** .8) ** .55)
            rows.append([(sg * (1.12 + .02) + .62 * k * math.cos(a), r.sc - (10.9 + 4.2 * t), 1.02 + .56 * k * math.sin(a) + .10 * t) for a in np.linspace(0, TAU, 33)[:-1]])
        f.loft(rows, "flug_gruen", True, True)
    nose_doors(B, f, A, r, *nl, .55, C["bauch"])
    B.put("verkleidung", f)
    A["triebwerke"] = []
    p = Netz()
    fest = turboprop("flug_weiss")
    for i, sg in enumerate((-1, 1)):
        T = at(sg * 4.05, r.sc - 7.75, 3.42)
        p.add(fest, T)
        B.put(f"dreh_{i}", propeller(1.95, 6, .30, "flug_dunkel", "flug_gruen"), T, local=True)
        A["triebwerke"].append([round(float(v), 3) for v in T[:3, 3]] + [1.95])
    B.put("gondeln", p)
    A["schub"] = dict(n=2)
    G = lambda n, sg: dict(name=n, g=dict(x=sg * 1.38, y=r.sc - 13.0, zt=1.05, r=.42, w=.27, cols=2, rows=1, k=.62, tilt=(sg * .52, 0), gap=.42), achse="y", grad=sg * 78)
    legs(B, A, r, [dict(name="bug", g=dict(x=0, y=r.sc - 3.0, zt=1.15, r=.27, w=.16, cols=2, rows=1, k=.55, lamps=True, scissor=1, brace=(0, r.sc - 2.4, 1.2)), achse="x", grad=98), G("links", -1), G("rechts", 1)])
    q = A["scheiben"][0][0][0]
    small_parts(B, A, r, dict(antennen=[(6, 0, .30, .34), (15.6, 0, .30, .34), (9, math.pi, .24, .30)], sonden=[(2.1, -.30)], blitz=[], wischer=[(q - .07, .22, q + .34, .06)]))
    zf = r.zc + fl
    A["cockpit"] = dict(s_auge=r.s_at(12, .46) + .80, boden=-.72, xp=.45, hw=.86, art="horn", s0=.32, s1=3.1, schirm=(.19, .19), decke=(.22, 1.60, .46, .44, 1.0), auge=1.17, d=.06, pult=.68, konsole_b=.26)
    fk.cabin(B, A, r, wins, panes, A)
    fk.cockpit(B, A, r, panes, A)
    seats(A, "sitz_eco_gruen", 15, (-.94, -.48, .48, .94), r, .79, zf, 5.55)
    y = lambda s: r.sc - s
    fk.galley(B, "kueche_0", .28, .95, y(4.98), zf, 1.70, 1, .50)
    fk.lavatory(B, 0, .27, 1.12, y(18.5), y(17.5), zf, 1.86, "x-")
    fk.galley(B, "kueche_1", -.80, .80, y(19.5), zf, 1.80, 1, .50)
    A["blicke"] = dict(kabine=(0, 5.0, 1.55, 0, 16, .95), sitzplatz=(.93, 9.6, 1.14, 1.3, 7.8, 1.0), tuer=(.15, 5.0, 1.55, -1.3, 3.4, .8))
    A["flug"] = dict(masse=21000, S=61, b=27.0, c=2.35, schub=2 * 37000, leistung=2 * 1850000, prop=True, cd0=.026, e=.82, clmax=1.6, clmax_kl=2.75, vr=53, vapp=54, vmax=125, hoehe_max=3000)
    return finish(B, A, r)


def klein():
    """Neunsitzer: 14,4 m, eine Propellerturbine, festes Fahrwerk."""
    L, R = 14.4, .84
    top = [(0, .14), (.5, .26), (1.6, .36), (2.35, .42), (2.7, .56), (3.35, .86), (4, .94), (5, .95), (7.5, .93), (10.5, .80), (12.6, .66), (14.4, .52)]
    bot = [(0, -.34), (.4, -.62), (1.4, -.80), (2.8, -.86), (7.2, -.84), (9, -.66), (11.5, -.18), (14.4, .34)]
    wid = [(0, .24), (.5, .42), (1.6, .60), (2.8, .74), (4, .83), (7.2, .83), (9.2, .66), (12, .32), (14.4, .07)]
    mid = [(0, -.10), (1, -.10), (3, -.05), (8, 0), (11, .25), (14.4, .43)]
    r = Rumpf(L, R, 1.95, 5.9, top, bot, wid, mid)
    fl = -.62
    A = dict(name="klein", titel="Bourgogne B-9", boden=fl, step=.30, seg=72, fenster=(.40, .40, .98), fenster_s=[6.05, 7.05, 8.05], lichter={}, sitze=[], fenster_ab=0, einziehbar=False)
    A["tueren"] = [dict(name="L1", seite=-1, s0=8.42, s1=9.10, h=1.30, r=.12, art="treppe", grad=-140, stufen=4, abstand=.13, dicke=.08)]
    A["klappen"] = [(.9, 2.0, -.35, .16, 1), (.9, 2.0, -.35, .16, -1)]
    A["scheiben"] = screens(r, .40, .80, 1.8, 43, 0, (.50, .46))
    C = dict(grund="flug_creme", bauch="flug_wein", bauch_winkel=122, schwung=[], tuerrand="flug_wein", linien=[(-.02, .07, 1.0, 13.6, "flug_wein"), (-.10, -.055, 1.0, 12.8, "flug_gold")],
             schrift=[dict(txt="F-BRGN", font="BebasNeue", h=.34, s=9.75, z=.30, mat="flug_wein", sp=.03)])
    B = Baum("klein")
    A["kabine"] = dict(d=.055, s0=4.75, s1=9.45, winkel=126, gang=[(-.18, .18)], fach=False, zonen=[dict(s0=4.9, s1=9.3, decke=[(0, .26, 1.445)], faecher=[])])
    A["waende"] = [dict(s=9.45, tuer=None)]
    wins, panes = fuselage(B, A, r, C)
    for i, d in enumerate(A["tueren"]):
        door(B, r, d, i, C, _livery_regions(r, C, d))
    W = dict(fluegel=[(.60, 4.87, 1.38, 2.22, .16, 5, 2), (.75, 4.88, 1.39, 2.2, .16, 5, 2), (7.3, 5.50, 1.98, 1.22, .13, 5.5, -1), (7.6, 5.62, 2.06, 1.05, .12, 30, -1), (7.85, 5.95, 2.45, .72, .10, 65, 0), (7.98, 6.30, 2.85, .42, .10, 74, 0)],
             zonen=[(.60, .95, None, None), (.95, 4.4, .72, "klappe1"), (4.4, 4.55, None, None), (4.55, 7.0, .74, "querruder"), (7.0, 7.98, None, None)],
             schienen=[(1.9, .75, .045), (3.6, .7, .04)], licht_x=7.4, mat="flug_creme",
             hoehe=[(0, 12.95, 4.52, 1.38, .11, 0, 0), (2.62, 13.38, 4.54, .82, .10, 0, 0)], hoehe_cut=.64, hoehe_innen=.05, leitwerk="flug_creme",
             seite=[(0, 10.3, 2.66, 3.75, .05, 90, 0), (0, 11.75, 3.05, 2.3, .10, 90, 0), (0, 12.95, 4.50, 1.48, .11, 90, 0)], seite_cut=.66, seite_ruder=(.18, .93), flosse_mat="flug_wein", emblem=(12.95, 3.75, .40, "flug_gold"))
    tail_and_wings(B, A, r, W)
    f = Netz()
    S = fairing(f, r, 4.2, 8.0, .80, -.70, -.95, "flug_wein")
    B.put("verkleidung", f)
    p = Netz()                                                          # Lufteinlass, Abgasrohre
    rows = [[(w * math.cos(a), r.sc - s, r.zc + z + h * math.sin(a)) for a in np.linspace(0, TAU, 29)[:-1]] for s, w, h, z in ((-.03, .15, .055, -.46), (.02, .175, .075, -.46), (.5, .20, .10, -.55), (1.2, .16, .08, -.72))]
    p.loft(rows, "flug_wein", False, True)
    p.loft([rows[0], [(q[0] * .86, q[1] - .10, r.zc - .46 + (q[2] - r.zc + .46) * .8) for q in rows[0]]], "flug_chrom", False, True, "flug_spalt")
    for sg in (-1, 1):
        p.tube([(sg * .40, r.sc - .75, r.zc - .12), (sg * .60, r.sc - .95, r.zc - .16), (sg * .68, r.sc - 1.30, r.zc - .20)], [.085, .09, .085], "flug_chrom", 18, False)
        p.tube([(sg * .68, r.sc - 1.29, r.zc - .20), (sg * .62, r.sc - 1.05, r.zc - .17)], [.075, .07], "flug_spalt", 18)
        for j in range(4):
            q = r.S(np.array([.62 + j * .10]), np.array([sg * r.v_at(.62 + j * .1, -.33)]))[0]
            p.rbox((q[0] + sg * .003, q[1], q[2]), (.012, .045, .14), "flug_spalt", .004)
    B.put("gondeln", p)
    T = at(0, r.sc + .17, r.zc - .10)
    B.put("dreh_0", propeller(1.33, 5, .22, "flug_dunkel", "flug_chrom"), T, local=True)
    A["triebwerke"] = [[0, round(r.sc + .17, 3), round(r.zc - .10, 3), 1.33]]
    A["schub"] = dict(n=1)
    G = lambda n, sg: dict(name=n, g=dict(x=sg * 1.95, y=r.sc - 6.5, zt=1.38, r=.29, w=.19, cols=1, rows=1, k=.48, tilt=(sg * .10, 0)), achse="y", grad=0)
    legs(B, A, r, [dict(name="bug", g=dict(x=0, y=r.sc - 1.55, zt=1.25, r=.22, w=.15, cols=1, rows=1, k=.42, lamps=True, scissor=1), achse="x", grad=0), G("links", -1), G("rechts", 1)])
    for g, sz_ in zip(A["fahrwerk"], ((.22, .13), (.29, .16), (.29, .16))):
        B.put("spat_" + g["name"], spat(*sz_), at(g["x"], g["y"], g["r"] + .03), parent=bpy.data.objects["bein_" + g["name"]], local=True)
    q = A["scheiben"][0][0][0]
    small_parts(B, A, r, dict(antennen=[(5.6, 0, .22, .24), (8.8, 0, .22, .24)], sonden=[], blitz=[], wischer=[(q - .05, .22, q + .26, .06)]))
    zf = r.zc + fl
    A["cockpit"] = dict(s_auge=4.32, boden=fl, xp=.36, hw=.64, art="horn", s0=2.45, s1=4.78, schirm=(.165, .165), auge=1.17, d=.045, pult=.72, konsole_b=.15, schirm_unten=False, pulthoehe=.32, blend=.34)
    fk.cabin(B, A, r, wins, panes, A)
    fk.cockpit(B, A, r, panes, A)
    seats(A, "sitz_klein", 3, (-.47, .47), r, .95, zf, 6.05)
    A["sitze"].append(["sitz_klein", .47, round(r.sc - 8.9, 3), round(zf, 3)])
    A["blicke"] = dict(kabine=(0, 9.2, 1.25, 0, 4.5, .85), sitzplatz=(.44, 7.05, 1.14, .8, 5.6, .95))
    A["flug"] = dict(masse=4200, S=25.8, b=15.9, c=1.72, schub=16500, leistung=895000, prop=True, cd0=.031, e=.80, clmax=1.55, clmax_kl=2.35, vr=39, vapp=42, vmax=100, hoehe_max=3000)
    return finish(B, A, r)


def _livery_regions(r, C, d):
    """Lackflächen im Bereich einer Tür (Bauch und Heckschwung), damit das Türblatt zum Rumpf passt."""
    R, L = r.R, r.L
    out = []
    vmax = math.pi * R
    be = math.radians(C.get("bauch_winkel", 118)) * R
    if C.get("bauch"):
        for sg in (1, -1):
            a = [(s, sg * (be + (vmax - be) * max(0, 1 - s / (R * 1.6)) ** 2)) for s in np.linspace(.01, L, 60)]
            out.append(([a + [(L + 1, sg * (vmax + 1)), (.0, sg * (vmax + 1))]], C["bauch"]))
    for s_top, s_bot, bend, m in C["schwung"]:
        q = [(s_top + (s_bot - s_top) * ((abs(a) / math.pi) ** bend), a * R) for a in np.linspace(-math.pi, math.pi, 73)]
        out.append(([q + [(L + 1, vmax), (L + 1, -vmax)]], m))
    for k in C.get("linien", []):
        for sg in (1, -1):
            up = [(s, sg * r.v_at(s, k[1])) for s in np.linspace(k[2], k[3], 80)]
            lo = [(s, sg * r.v_at(s, k[0])) for s in np.linspace(k[3], k[2], 80)]
            out.append(([up + lo], k[4]))
    return out


TYPEN = {"gross": gross, "mittel": mittel, "regio": regio, "klein": klein}
