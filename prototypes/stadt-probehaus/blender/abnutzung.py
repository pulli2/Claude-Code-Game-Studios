"""Alterung von Stuck und Werkstein: gebrochene Kanten, Unebenheit, Ausbrüche und Vertexfarben.

altern(ob, seed) arbeitet auf fertig zusammengefügten Netzen in Hauskoordinaten (Straße bei -y) und ändert nur Inseln,
die ganz aus Zier- und Steinmaterial bestehen. Die Materialien heißen danach "<name>_alt" (src/shaders/stein.gdshader).
Vertexfarbe "Color" (linear): R Kantenabnutzung, G Verdeckung, B Wasser (Oberseiten: beregnet; Wandflächen: Nähe zur
Tropfkante darüber). Reines Weiß bedeutet "keine Daten", echte Werte bleiben deshalb unter 0,95.
"""
import math
import random
from collections import Counter

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MATS = ("stuck", "stein_hell", "stein_grau", "granit")
FASE = .004                               # Breite der gebrochenen Kante
FASE_BIS = 7.5                            # darüber ist die Fase von der Straße aus nicht mehr zu sehen
RAND = .7                                 # nur Bauteile, die höchstens so weit ins Haus reichen


# ---- Rauschen --------------------------------------------------------------------------------------------
def _hash(i, seed):
    h = (i[:, 0] * 73856093) ^ (i[:, 1] * 19349663) ^ (i[:, 2] * 83492791) ^ (seed * 2654435)
    h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def rauschen(p, f, seed):
    """Glattes Wertrauschen 0..1 an den Punkten p (n x 3), Frequenz f je Meter."""
    q = np.asarray(p) * f + 100.0
    i = np.floor(q).astype(np.int64)
    t = q - i
    t = t * t * (3 - 2 * t)
    out = np.zeros(len(q))
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2])
        out += _hash(i + o, seed) * np.prod(np.where(o, t, 1 - t), axis=1)
    return out


# ---- Netz ------------------------------------------------------------------------------------------------
def _inseln(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        st, isl = [f], []
        while st:
            a = st.pop()
            isl.append(a)
            for v in a.verts:
                for b in v.link_faces:
                    if b.index not in seen:
                        seen.add(b.index)
                        st.append(b)
        out.append(isl)
    return out


def _teile(n, F):
    """Nummer des zusammenhängenden Teils je Punkt; ein Ausbruch darf nur sein eigenes Bauteil treffen."""
    p = list(range(n))
    for q in F:
        for a in q:
            while p[a] != a:
                p[a] = p[p[a]]
                a = p[a]
            b = q[0]
            while p[b] != b:
                b = p[b]
            p[a] = b
    for i in range(n):
        a = i
        while p[a] != a:
            a = p[a]
        p[i] = a
    return p


def _zuordnen(P, teil, bruch):
    """Bauteil je Ausbruch: das nahe Teil mit dem passendsten Hüllquader (Teile stoßen oft an derselben Ecke zusammen)."""
    teil, box, out = np.asarray(teil), {}, []
    for c, _, _, _, b in bruch:
        nah = np.abs(P - np.array(c)).max(1) < .06
        kandidaten = np.unique(teil[nah])
        for t in kandidaten:
            if t not in box:
                q = P[teil == t]
                box[t] = np.concatenate([q.min(0), q.max(0)])
        out.append(min(kandidaten, key=lambda t: np.abs(box[t] - b).sum(), default=-1))
    return out


def _abstand(z):
    """Unterteilung nach Höhe: unten fein, weit oben sieht man die Kante nur noch aus der Ferne."""
    return .085 if z < 6 else .13 if z < 9 else .20


def _fasen(bm, inseln):
    """Vorspringende Kanten brechen; liefert Kandidaten für Ausbrüche [(Ort a, Ort b, Richtung, Breite, Vorsprung, Hüllquader)]."""
    lay, kand = bm.faces.layers.int["fase"], []
    for isl in inseln:
        ed = sorted({e for f in isl for e in f.edges}, key=lambda e: e.index)
        y0 = min(v.co.y for f in isl for v in f.verts)
        P = np.array([v.co for f in isl for v in f.verts])
        box = np.concatenate([P.min(0), P.max(0)])
        scharf = []
        for e in ed:
            if len(e.link_faces) != 2 or max(v.co.y for v in e.verts) > .02:
                continue
            w = e.calc_face_angle_signed(0)
            if w > math.radians(38):
                a, b = e.link_faces
                L = max(e.calc_length(), 1e-6)
                br = min(a.calc_area(), b.calc_area()) / L if L > .02 else 0
                vor = math.exp(-(min(v.co.y for v in e.verts) - y0) / .03)
                scharf.append(e) if w > math.radians(50) and L > .012 and e.verts[0].co.z < FASE_BIS else None
                if L > .02 and a.normal.y < .7 and b.normal.y < .7:
                    n = (a.normal + b.normal).normalized()
                    p, q = sorted((v.co.copy() for v in e.verts), key=lambda c: tuple(round(x, 3) for x in c))
                    kand.append((p, q, n, br, vor, box))
        if scharf:
            r = bmesh.ops.bevel(bm, geom=scharf, offset=FASE, segments=1, affect="EDGES", clamp_overlap=True, profile=.5, material=-1)
            for f in r["faces"]:
                f[lay] = 1
    viel = [f for f in bm.faces if len(f.verts) > 4]               # Mehrecke in Vierecke zerlegen, sonst entstehen lange Splitter
    if viel:
        r = bmesh.ops.triangulate(bm, faces=viel, quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.join_triangles(bm, faces=r["faces"], cmp_materials=True, angle_face_threshold=.02, angle_shape_threshold=3.1)
    for f in bm.faces:                                             # Fasen, die schon im Bauteil stecken, zählen mit
        L = max(e.calc_length() for e in f.edges)
        if not f[lay] and f.calc_area() / max(L, 1e-6) < .0065 and sum(e.calc_face_angle_signed(0) > .5 for e in f.edges if len(e.link_faces) == 2 and e.calc_length() > L * .7) >= 2:
            f[lay] = 1
    return kand


def _raster(bm, grob=1.0):
    """Baut das Netz neu auf: Vierecke werden zu Rastern, gegenüberliegende Kanten behalten gleich viele Teile (bleibt geschlossen)."""
    bm.verts.index_update(), bm.edges.index_update(), bm.faces.index_update()
    par = list(range(len(bm.edges)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for f in bm.faces:
        if len(f.edges) == 4:
            l = f.loops
            for i in (0, 1):
                par[find(l[i].edge.index)] = find(l[i + 2].edge.index)
    lang = {}
    for e in bm.edges:
        r = find(e.index)
        q = e.calc_length() / _abstand((e.verts[0].co.z + e.verts[1].co.z) / 2)
        lang[r] = max(lang.get(r, 0), q)
    co = [v.co.copy() for v in bm.verts]
    teile = {}
    for e in bm.edges:
        n = max(1, round(lang[find(e.index)] / grob + .15))
        a, b = e.verts
        ids = [a.index]
        for i in range(1, n):
            ids.append(len(co))
            co.append(a.co.lerp(b.co, i / n))
        teile[e.index] = ids + [b.index]
    lay = bm.faces.layers.int["fase"]
    F, M, K = [], [], []
    for f in bm.faces:
        S = []
        for l in f.loops:
            t = teile[l.edge.index]
            S.append(t if t[0] == l.vert.index else t[::-1])
        if len(S) == 4:
            nu, nv = len(S[0]) - 1, len(S[1]) - 1
            lo, hi, li, re = S[0], S[2][::-1], S[3][::-1], S[1]
            g = [lo]
            for j in range(1, nv):
                row = [li[j]]
                for i in range(1, nu):                           # Coons-Fläche, folgt den Randkurven
                    u, v = i / nu, j / nv
                    row.append(len(co))
                    co.append(co[li[j]].lerp(co[re[j]], u) + co[lo[i]].lerp(co[hi[i]], v)
                              - co[lo[0]].lerp(co[lo[-1]], u).lerp(co[hi[0]].lerp(co[hi[-1]], u), v))
                g.append(row + [re[j]])
            g.append(hi)
            new = [(g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]) for j in range(nv) for i in range(nu)]
        else:
            new = [tuple(a for s in S for a in s[:-1])]
        F += new
        M += [f.material_index] * len(new)
        K += [f[lay]] * len(new)
    out = _bau(co, zip(F, M, K))
    bmesh.ops.triangulate(out, faces=[f for f in out.faces if len(f.verts) > 4])
    return out


def _bau(co, F):
    """bmesh aus Punkten und [(Ecken, Material, Fase)]; deckungsgleiche Flächenpaare ohne Dicke fallen weg."""
    F = list(F)
    out, z = bmesh.new(), Counter(tuple(sorted(q)) for q, _, _ in F)
    lay = out.faces.layers.int.new("fase")
    vs = [out.verts.new(c) for c in co]
    for q, m, k in F:
        if z[tuple(sorted(q))] == 1:
            f = out.faces.new([vs[a] for a in q])
            f.material_index, f[lay], f.smooth = m, k, True
    return out


def _schaeden(kand, r, dichte, frei):
    """Würfelt Ausbrüche: [(Ort, Richtung, Tiefe, Radius, Hüllquader des Bauteils)]."""
    out, ecken = [], {}
    kand.sort(key=lambda k: tuple(round(x, 3) for c in k[:3] for x in c))       # unabhängig von der Reihenfolge im Netz
    for a, b, n, br, vor, box in kand:
        L = (b - a).length
        unten = 1.7 if n.z < -.3 else 1.0
        sockel = 4.0 if a.z < .65 else 1.0
        fern = 1.0 if a.z < 6 else .55
        m = dichte * L * (.15 + .85 * vor) * unten * sockel * fern
        for _ in range(int(m) + (r.random() < m % 1)):
            d = (.004 + .018 * r.random() ** 2.2) * (1.15 if sockel > 1 else 1)
            d = min(d, br * .9 + .003)
            out.append((a.lerp(b, r.uniform(.02, .98)), n, d, d * r.uniform(1.6, 3.4) + .004, box))
        for p in (a, b):
            ecken.setdefault(tuple(round(c, 4) for c in p), []).append((n, br, vor, box))
    for p, q in sorted(ecken.items()):                             # Ecken, an denen Kanten aus verschiedenen Richtungen zusammenlaufen
        if min(a[0].dot(b[0]) for a in q for b in q) > .75 or r.random() > .75 * max(v[2] for v in q):
            continue
        n = sum((a for a, *_ in q), Vector()).normalized()
        d = min(.008 + .017 * r.random() ** 1.3, max(b[1] for b in q) * .9 + .004)
        out.append((Vector(p) - n * .002, n, d, d * r.uniform(2.0, 2.8), q[0][3]))
    einzeln = []                                                   # überlappende Ausbrüche ergäben Zacken: der größere bleibt
    for b in sorted(out, key=lambda b: -b[2]):
        if frei(b[0], b[1]) and all((b[0] - a[0]).length > 2.4 * (a[2] + b[2]) + .01 for a in einzeln):
            einzeln.append(b)
    return einzeln


def _tilt(n, r, s=.35):
    return (n + Vector((r.uniform(-s, s), r.uniform(-s, s), r.uniform(-s, s)))).normalized()


def _verfeinern(bm, bruch):
    """Netz nur rund um die Ausbrüche verdichten: Dreiecke nach festen Mustern teilen, damit alles geschlossen bleibt."""
    from mathutils.kdtree import KDTree
    lay = bm.faces.layers.int["fase"]
    bm.verts.index_update()
    co = [v.co.copy() for v in bm.verts]
    F = [(tuple(v.index for v in f.verts), f.material_index, f[lay]) for f in bm.faces]
    teil, P = _teile(len(co), [q for q, _, _ in F]), np.array(co).reshape(-1, 3)
    eigen = _zuordnen(P, teil, bruch)
    for _ in range(4):
        E = sorted({(min(a, b), max(a, b)) for q, _, _ in F for a, b in zip(q, q[1:] + q[:1])})
        L = [(co[a] - co[b]).length for a, b in E]
        kd = KDTree(len(E))
        for i, (a, b) in enumerate(E):
            kd.insert((co[a] + co[b]) / 2, i)
        kd.balance()
        mitte = {}
        for (c, n, d, R, _), wem in zip(bruch, eigen):
            weit = min(R, d * 2.4 + .004)                          # so weit reicht der Schnitt an einer rechtwinkligen Kante
            ziel = max(weit * .5, .0075)
            for _, i, _ in kd.find_range(c, weit + .09):
                if L[i] > ziel and E[i] not in mitte and teil[E[i][0]] == wem:
                    a, b = co[E[i][0]], co[E[i][1]]
                    t = max(0, min(1, (c - a).dot(b - a) / L[i] ** 2))
                    if (a.lerp(b, t) - c).length < weit:
                        mitte[E[i]] = len(co)
                        co.append((a + b) / 2)
                        teil.append(wem)
        if not mitte:
            break
        m = lambda a, b: mitte.get((min(a, b), max(a, b)))
        G = []
        for q, k, l in F:
            if not any(m(a, b) for a, b in zip(q, q[1:] + q[:1])):
                G.append((q, k, l))
                continue
            if len(q) == 4:
                kurz = (co[q[0]] - co[q[2]]).length <= (co[q[1]] - co[q[3]]).length
                T = [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if kurz else [(q[1], q[2], q[3]), (q[1], q[3], q[0])]
            else:
                T = [q]
            for t in T:
                h = [m(t[0], t[1]), m(t[1], t[2]), m(t[2], t[0])]
                z = sum(x is not None for x in h)
                if z == 1:
                    while h[0] is None:
                        t, h = t[1:] + t[:1], h[1:] + h[:1]
                    N = [(t[0], h[0], t[2]), (h[0], t[1], t[2])]
                elif z == 2:
                    while h[2] is not None:
                        t, h = t[1:] + t[:1], h[1:] + h[:1]
                    N = [(h[0], t[1], h[1]), (t[0], h[0], h[1]), (t[0], h[1], t[2])]
                elif z == 3:
                    N = [(t[0], h[0], h[2]), (h[0], t[1], h[1]), (h[2], h[1], t[2]), (h[0], h[1], h[2])]
                else:
                    N = [t]
                G += [(x, k, l) for x in N]
        F = G
    return _bau(co, F)


def _formen(bm, bruch, seed):
    """Verschiebt die Punkte: Unebenheit, bestoßene Kanten, Ausbrüche. Liefert (alte Orte, Bruchmaß)."""
    P = np.array([v.co for v in bm.verts]).reshape(-1, 3)
    lay = bm.faces.layers.int["fase"]
    kante = np.array([any(f[lay] for f in v.link_faces) for v in bm.verts], bool)
    N = np.array([v.normal for v in bm.verts]).reshape(-1, 3)
    D = np.stack([(rauschen(P, 3.1, seed + i) - .5) * .0022 + (rauschen(P, 11.0, seed + 5 + i) - .5) * .0010 for i in range(3)], 1)
    stoss = np.clip(rauschen(P, 14.0, seed + 9) - .52, 0, 1) * .007 * kante
    fest = np.clip(-P[:, 1] / .03, 0, 1)[:, None]                   # am Wandanschluss ruhig, damit keine Spalten aufgehen
    Q = P + (D - N * stoss[:, None]) * fest + N * .0012 * (1 - fest)   # knapp vor der Leibung, sonst flimmern gleiche Ebenen
    tief = np.zeros(len(P))
    fein = rauschen(P, 55.0, seed + 21) * .65 + rauschen(P, 130.0, seed + 22) * .35 - .5
    bm.verts.index_update()
    teil = np.array(_teile(len(P), [[v.index for v in f.verts] for f in bm.faces]))
    for (c, n, d, R, _), wem in zip(bruch, _zuordnen(P, teil, bruch)):
        c, n = np.array(c), np.array(n)
        near = np.nonzero((np.abs(P - c).max(1) < R * 1.4) & (teil == wem))[0]
        v = Q[near] - c
        h = v @ n
        rho = np.linalg.norm(v - h[:, None] * n, axis=1) / R
        s = h + d * (1 - rho ** 2) + fein[near] * d * .55
        ok = (s > 0) & (rho < 1) & (h > -d * 1.8)
        i = near[ok]
        Q[i] -= n * s[ok][:, None]
        tief[i] = np.maximum(tief[i], s[ok])
    for v, q in zip(bm.verts, Q):
        v.co = q
    return P, tief, kante


def _normalen(bm):
    """Flächengewichtete Eckennormalen: Flächen bleiben flach, Fasen laufen weich, Bruchkanten über 50 Grad bleiben hart."""
    bm.normal_update()
    grenze, out = math.cos(math.radians(50)), []
    fl = {f: (np.array(f.normal), f.calc_area()) for f in bm.faces}
    for f in bm.faces:
        n0 = fl[f][0]
        for l in f.loops:
            s = np.zeros(3)
            for g in l.vert.link_faces:
                n, a = fl[g]
                if n @ n0 > grenze:
                    s += n * a
            k = math.sqrt(s @ s)
            out.append(s / k if k > 1e-12 else n0)
    return out


# ---- Vertexfarben ------------------------------------------------------------------------------------------
STRAHLEN = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]


def _farben(bm, P, tief, kante, bvh, seed):
    """Vertexfarben aus Kantenlage, Umgebungsverdeckung (Strahlen gegen das Haus) und Regen."""
    bm.normal_update()
    n = len(P)
    C = np.zeros((n, 4), np.float32)
    C[:, 3] = 1
    ra, lay = rauschen(P, 6.0, seed + 31), bm.faces.layers.int["fase"]
    up = Vector((0, 0, 1))
    for i, v in enumerate(bm.verts):
        no, hohl = v.normal, 0.0
        if kante[i]:                                               # schmale Profilstege nutzen sich weniger ab als breite Kanten
            br = min((f.calc_area() / max(max(e.calc_length() for e in f.edges), 1e-5) for f in v.link_faces if not f[lay]), default=0)
            C[i, 0] = (.35 + .4 * min(1, br / .03)) * (.6 + .6 * ra[i])
        else:
            L = [(v.co - e.other_vert(v).co) for e in v.link_edges]
            k = [2 * no.dot(q) / q.length_squared for q in L if q.length_squared > 1e-10]
            k = sum(k) / max(len(k), 1) * .006                     # Krümmung: 1 cm Radius ergibt 0,6
            C[i, 0] = min(.75, max(0, k))
            hohl = min(.5, max(0, -k))
        if tief[i] > .0006:
            C[i, 0] = .94
        o = Vector(P[i]) + no * .008
        if P[i][1] > .3:
            C[i, 1] = .5
            continue
        su = ge = 0.0
        for d in STRAHLEN:
            c = d.dot(no)
            if c > .15:
                ge += c
                q = bvh.ray_cast(o, d, .35)[3]
                if q is not None:
                    su += c * (1 - q / .35)
        C[i, 1] = min(1.0, su / max(ge, 1e-3) * 1.35 + hohl)
        q = bvh.ray_cast(o, up, 1.6)[3]
        if no.z > .35:
            C[i, 2] = .9 if q is None else .9 * min(1, q / 1.6) ** 1.5
        elif no.z > -.35:
            C[i, 2] = .22 if q is None else .85 * max(0, 1 - q / .6)
    return np.minimum(C, [.94, .94, .94, 1])


def umgebung(obs):
    """BVH aller Netze eines Hauses für die Verdeckung."""
    V, F = [], []
    for o in obs:
        k = len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        F += [[a + k for a in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)


def altern(ob, seed, mats=MATS, bvh=None, dichte=.5, geometrie=True, budget=28000):
    """Altert die Stein- und Stuckteile eines Hausnetzes zur Straße. seed: Zahl oder Hausname.

    bvh: umgebung([...]) des Hauses; ohne Angabe nur das Netz selbst. dichte: Ausbrüche je Meter vorderster Kante.
    budget: höchstens so viele zusätzliche Dreiecke; reiche Fassaden werden gröber unterteilt und bekommen weniger Ausbrüche.
    geometrie=False benennt nur die Materialien um (Fernhäuser). Dichte weiche Netze (Ornamente) bekommen nur Farben.
    """
    seed = seed if isinstance(seed, int) else sum(ord(c) * 131 ** i for i, c in enumerate(seed)) % 100003
    me, r = ob.data, random.Random(seed)
    stein = {i for i, m in enumerate(me.materials) if m and m.name in mats}
    if not stein:
        return 0
    vorher = sum(len(p.vertices) - 2 for p in me.polygons)
    if geometrie:
        bvh = bvh or umgebung([ob])
        rest = bmesh.new()
        rest.from_mesh(me)
        lay = rest.faces.layers.int.new("fase")
        rest.faces.index_update()
        kantig, weich = [], []                                      # Listen von Inseln: neu formen oder nur einfärben
        for isl in _inseln(rest):
            if any(f.material_index not in stein for f in isl):
                continue
            y = [v.co.y for f in isl for v in f.verts]
            if min(y) > .05 or max(y) > RAND:
                continue
            trittstufe = max(v.co.z for f in isl for v in f.verts) < .05
            glatt = sum(f.smooth for f in isl) > len(isl) * .5
            (weich if glatt or trittstufe else kantig).append(isl)
        for isl in kantig:
            for f in isl:
                f[lay] = 2
        for isl in weich:
            for f in isl:
                f[lay] = 3
        neu = []
        for k in (2, 3):
            b = rest.copy()
            l = b.faces.layers.int["fase"]
            bmesh.ops.delete(b, geom=[f for f in b.faces if f[l] != k], context="FACES")
            for f in b.faces:
                f[l] = 0
            b.verts.index_update()
            neu.append(b)
        bmesh.ops.delete(rest, geom=[f for f in rest.faces if f[lay] >= 2], context="FACES")
        a, w = neu
        dreiecke = lambda b: sum(len(f.verts) - 2 for f in b.faces)
        basis = dreiecke(a)
        bmesh.ops.join_triangles(a, faces=[f for f in a.faces if len(f.verts) == 3], cmp_materials=True,
                                 angle_face_threshold=.002, angle_shape_threshold=1.2)
        a.normal_update(), a.faces.index_update(), a.edges.index_update(), a.verts.index_update()

        def frei(c, n):                                            # nicht dort, wo ein anderes Bauteil anstößt
            o = c + n * .012
            u = c - Vector((n.x, n.y, 0)) * .02 + Vector((0, 0, -.012))
            if n.z < -.2 and bvh.ray_cast(u, Vector((0, 0, -1)), .2)[3] is not None:
                return False                                       # steht auf einem anderen Bauteil, etwa Fasche auf Sohlbank
            return all(bvh.ray_cast(o, Vector(d), l)[3] is None for d, l in (((0, -1, 0), .3), ((0, 0, -1), .03), (n, .06)))
        kand = _fasen(a, _inseln(a))
        for f in a.faces:                                          # neue Flächen der Fase ohne gültiges Material: Nachbar gilt
            if f.material_index not in stein:
                f.material_index = next((g.material_index for e in f.edges for g in e.link_faces if g.material_index in stein), min(stein))
        grob, bruch = 1.0, _schaeden(kand, r, dichte, frei)
        a2 = _raster(a)
        while dreiecke(a2) - basis > budget * .7 and grob < 4:
            a2.free()
            grob *= 1.3
            a2 = _raster(a, grob)
        platz = max(0, budget - dreiecke(a2) + basis) // 200        # ein Ausbruch kostet rund 200 Dreiecke
        if len(bruch) > platz:                                     # die größten bleiben, sie prägen das Bild
            bruch = sorted(sorted(bruch, key=lambda b: -b[2] * r.uniform(.5, 1))[:platz], key=lambda b: tuple(b[0]))
        bruch = [(c, _tilt(n, r), d, R, box) for c, n, d, R, box in bruch]
        a2 = _verfeinern(a2, bruch)
        a2.normal_update()
        P, tief, kante = _formen(a2, bruch, seed)
        farbe = [None, _farben(a2, P, tief, kante, bvh, seed)]
        w.normal_update()
        Pw = np.array([v.co for v in w.verts]).reshape(-1, 3)
        farbe.append(_farben(w, Pw, np.zeros(len(Pw)), np.zeros(len(Pw), bool), bvh, seed))
        farbe[0] = np.ones((len(rest.verts), 4), np.float32)
        nor = _normalen(a2)
        uv = a2.loops.layers.uv.new("UVMap")
        for f in a2.faces:                                         # Würfelprojektion wie in kit.to_mesh
            n = f.normal
            ax = max(range(3), key=lambda q: abs(n[q]) - (.02 if q == 0 else 0))
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (c.x, c.y) if ax == 2 else (c.x, c.z) if ax == 1 else (c.y, c.z)
        n0 = sum(len(f.loops) for f in rest.faces)
        ziel = bmesh.new()
        for b in (rest, a2, w):
            t = bpy.data.meshes.new("t")
            b.to_mesh(t)
            ziel.from_mesh(t)
            bpy.data.meshes.remove(t)
        ziel.faces.layers.int.remove(ziel.faces.layers.int["fase"])
        ziel.to_mesh(me)
        C = np.concatenate(farbe)
        for b in (rest, a, a2, w, ziel):
            b.free()
        at = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", C.ravel())
        me.color_attributes.active_color = at
        me.update()
        ln = np.zeros(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get("vector", ln)
        ln = ln.reshape(-1, 3)
        ln[n0:n0 + len(nor)] = np.array(nor, np.float32).reshape(-1, 3)
        me.normals_split_custom_set(ln.tolist())
    for i in stein:
        n = me.materials[i].name + "_alt"
        me.materials[i] = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    nachher = sum(len(p.vertices) - 2 for p in me.polygons)
    if geometrie:
        print(f"altern {ob.name}: {vorher} -> {nachher} Dreiecke, {len(bruch)} Ausbrüche, {len(kantig)} + {len(weich)} Teile")
    return nachher - vorher
