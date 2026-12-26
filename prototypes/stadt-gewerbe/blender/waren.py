"""Waren für Supermarkt und Tankstelle: Packungen aus der Bildtafel `ware`, Obst aus verkleinerten Poly-Haven-Scans, Regale und Kühlmöbel.

Alle Packungen stehen auf z = 0, Vorderseite nach -y. PACK: Name -> (Netz, Breite, Tiefe, Höhe, stapelbar).
"""
from gewerbekern import *  # noqa: F401,F403

MODELLE = os.environ.get("STADT_MODELLE", "/home/user/stadt/assets/models")


# ---- Packungen -----------------------------------------------------------------------------------------------------------------------
def kasten(key, w, h, d, mat="ware", schraeg=0.0):
    """Faltschachtel: Bild vorn und hinten, Seiten in der Farbe des Randes. schraeg: Giebel wie beim Getränkekarton."""
    q = Netz()
    x, y = w / 2, d / 2
    v, s, o = uv(key), teil_uv(key, .005, .04, .05, .96), teil_uv(key, .05, .955, .95, .995)
    zt = h - schraeg
    k = teil_uv(key, 0, 0, 1, zt / h)
    blatt(q, [(-x, -y, 0), (x, -y, 0), (x, -y, zt), (-x, -y, zt)], (0, -1, 0), k if schraeg else v, mat)
    blatt(q, [(x, y, 0), (-x, y, 0), (-x, y, zt), (x, y, zt)], (0, 1, 0), k if schraeg else v, mat)
    blatt(q, [(-x, y, 0), (-x, -y, 0), (-x, -y, zt), (-x, y, zt)], (-1, 0, 0), s, mat), blatt(q, [(x, -y, 0), (x, y, 0), (x, y, zt), (x, -y, zt)], (1, 0, 0), s, mat)
    if schraeg:
        n = np.array([0, -schraeg * .7, y])
        n /= np.linalg.norm(n)
        g = teil_uv(key, 0, zt / h, 1, 1)
        a = zt + schraeg * .72
        blatt(q, [(-x, -y, zt), (x, -y, zt), (x, -.002, a), (-x, -.002, a)], tuple(n), g, mat), blatt(q, [(x, y, zt), (-x, y, zt), (-x, .002, a), (x, .002, a)], (0, -n[1], n[2]), g, mat)
        for e in (-1, 1):
            q.raw([(e * x, -y, zt), (e * x, y, zt), (e * x, 0, a)], [(e, 0, 0)] * 3, [(o[0], o[1])] * 3, [(0, 1, 2) if e > 0 else (0, 2, 1)], mat)
        q.rbox((0, 0, a + .008), (w, .005, .022), "papier", .001, 1)
    else:
        blatt(q, [(-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)], (0, 0, 1), o, mat)
    return q


def mantel(q, key, prof, n=14, mal=2, mat="ware", von=0.0):
    """Etikett rund um einen Drehkörper; prof [(r, z)] von unten nach oben, das Bild liegt `mal` mal um den Umfang."""
    u0, v0, u1, v1 = uv(key)
    zs = [z for _, z in prof]
    V, N, U, F = [], [], [], []
    m = n * mal
    for k in range(mal):
        for i in range(n + 1):
            t = TAU * (k * n + i - n / 2) / m + von
            for r, z in prof:
                V.append((r * math.sin(t), -r * math.cos(t), z)), N.append((math.sin(t), -math.cos(t), 0)), U.append((u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * (z - zs[0]) / (zs[-1] - zs[0])))
    p = len(prof)
    for k in range(mal):
        for i in range(n):
            a = (k * (n + 1) + i) * p
            for j in range(p - 1):
                F += [(a + j, a + p + j, a + p + j + 1), (a + j, a + p + j + 1, a + j + 1)]
    q.raw(V, N, U, F, mat)
    return q


def farbig(q, key, prof, n=14, o=(0, 0, 0), mat="ware_folie"):
    """Drehkörper in einer glatten Farbe der Bildtafel (f:rot ...)."""
    k = Netz().revolve(prof, "x", n, "z", o)
    u0, v0, u1, v1 = uv("f:" + key, 12)
    umfaerben(k, ((u0 + u1) / 2, (v0 + v1) / 2), mat)
    q.add(k)
    return q


def umfaerben(k, p, mat):
    """Alle Flächen eines Netzes auf einen Punkt der Bildtafel legen."""
    k.T = [np.tile(np.array(p, float), (len(a), 1)) for a in k.T]
    k.mats = [mat] * len(k.mats)
    return k


def dose(key, r=.037, h=.11, deckel="silber", mal=2):
    q = Netz()
    mantel(q, key, [(r, .004), (r, h - .005)], 9, mal)
    farbig(q, deckel, [(.0005, .003), (r - .002, 0), (r + .001, .002), (r, .006)], 16), farbig(q, deckel, [(r, h - .006), (r + .001, h - .002), (r - .002, h), (r - .005, h - .004), (.0005, h - .004)], 16)
    return q


def getraenkedose(key, r=.033, h=.122, mal=2):
    q = Netz()
    mantel(q, key, [(r, .010), (r, h - .016)], 9, mal, "ware_folie")
    farbig(q, "silber", [(.0005, .006), (.022, .006), (.024, 0), (r, .011)], 16), farbig(q, "silber", [(r, h - .017), (.027, h - .003), (.0265, h), (.025, h - .003), (.0005, h - .004)], 16)
    q.rbox((0, -.006, h - .0025), (.014, .022, .0015), "alu_hell", .0005, 1)
    return q


def pet(key, inhalt, deckel, r=.043, h=.31, z0=.10, z1=.20):
    """Flasche mit Banderole."""
    q = Netz()
    farbig(q, inhalt, [(.0005, .008), (r * .5, .006), (r * .85, 0), (r, .018), (r, z0 - .008), (r * .97, z0)], 16)
    mantel(q, key, [(r * .985, z0), (r * .985, z1)], 9, 2, "ware_folie")
    farbig(q, inhalt, [(r * .97, z1), (r, z1 + .008), (r, h * .74), (r * .80, h * .84), (.015, h * .92), (.0135, h - .018)], 16)
    farbig(q, deckel, [(.0135, h - .020), (.0155, h - .018), (.0155, h - .002), (.0005, h)], 12)
    return q


def glasflasche(key, inhalt, deckel, r=.035, h=.26):
    q = Netz()
    farbig(q, inhalt, [(.0005, .004), (r * .9, 0), (r, .010), (r, h * .60), (r * .72, h * .72), (.014, h * .80), (.013, h - .02)], 16)
    mantel(q, key, [(r + .0006, h * .12), (r + .0006, h * .56)], 9, 2), farbig(q, deckel, [(.0135, h - .03), (.015, h - .028), (.015, h - .001), (.0005, h)], 12)
    return q


def spender(key, farbe, deckel, w=.075, d=.045, h=.21):
    """Flache Flasche für Pflege und Spülmittel."""
    q = Netz()
    O = lambda k, z: [(w / 2 * k * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), d / 2 * k * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)), z) for t in np.linspace(0, TAU, 21)[:-1]]
    k = Netz().loft([O(.92, 0), O(1, .006), O(1, h * .72), O(.90, h * .80), O(.45, h * .85)], "x")
    a = uv("f:" + farbe, 12)
    q.add(umfaerben(k, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), "ware_folie"))
    for s in (-1, 1):
        u = uv(key)
        P = [(s * -w * .40, s * -(d / 2 + .0012), h * .06), (s * w * .40, s * -(d / 2 + .0012), h * .06), (s * w * .40, s * -(d / 2 + .0012), h * .70), (s * -w * .40, s * -(d / 2 + .0012), h * .70)]
        blatt(q, P, (0, -s, 0), u, "ware_folie")
    farbig(q, deckel, [(.017, h * .84), (.018, h * .86), (.017, h - .002), (.0005, h)], 14)
    return q


def kanister(key, farbe, deckel, w=.19, d=.13, h=.28):
    q = Netz()
    a = uv("f:" + farbe, 12)
    k = Netz().rbox((0, 0, h * .42), (w, d, h * .84), "x", .018, 2).rbox((w * .06, 0, h * .93), (w * .62, .035, .024), "x", .010, 2).rbox((-w * .22, 0, h * .87), (.030, .032, h * .13), "x", .008, 1).rbox((w * .34, 0, h * .87), (.030, .032, h * .13), "x", .008, 1)
    q.add(umfaerben(k, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), "ware_folie"))
    for s, r in ((0, 0), (1, math.pi)):
        p = Netz()
        aufdruck(p, key, -w * .42, h * .07, w * .42, h * .74, -d / 2 - .001, "ware_folie")
        q.add(p, at(0, 0, 0, r))
    farbig(q, deckel, [(.021, h * .83), (.023, h * .85), (.023, h * .95), (.0005, h * .96)], 14, (-w * .36, 0, 0))
    return q


def tuete(key, w=.19, h=.27, d=.07, stand=False, mat="ware_folie"):
    """Gefüllte Tüte mit Schweißnaht; stand: mit Boden wie eine Kaffeepackung."""
    q = Netz()
    n, m = 7, 8
    u0, v0, u1, v1 = uv(key)
    for s in (-1, 1):
        P, U = [], []
        for j in range(m + 1):
            v = j / m
            for i in range(n + 1):
                a = i / n * 2 - 1
                bauch = (1 - abs(a) ** 2.6) ** .8 * (min(1, (1 - v) * 5) if stand else min(1, math.sin(min(max(v, 0), 1) * math.pi) * 1.5) ** .8)
                rnd = 1 - .035 * math.sin(v * math.pi)
                P.append((a * w / 2 * rnd, -d / 2 * bauch - .0008, v * h + .003 * math.sin(a * 9 + j)))
                U.append((u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * v))
        P = np.array(P)
        G = P.reshape(m + 1, n + 1, 3)
        N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)).reshape(-1, 3)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        N[N[:, 1] > 0] *= -1
        F = [t for j in range(m) for i in range(n) for a in (j * (n + 1) + i,) for t in ((a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1))]
        p = Netz()
        p.raw([tuple(x) for x in P], [tuple(x) for x in N], U, F, mat)
        q.add(p, at(0, 0, 0, 0 if s < 0 else math.pi))
    return q


def becher_ware(key, r=.036, h=.085, deckel="silber"):
    q = Netz()
    mantel(q, key, [(r * .82, .002), (r, h - .006)], 9, 2)
    farbig(q, deckel, [(r + .003, h - .007), (r + .004, h - .003), (r + .001, h), (.0005, h)], 16)
    return q


def glas_ware(key, inhalt, deckel="gold", r=.036, h=.11):
    q = Netz()
    farbig(q, inhalt, [(.0005, .003), (r * .9, 0), (r, .008), (r, h * .72), (r * .84, h * .82)], 16)
    mantel(q, key, [(r + .0006, h * .12), (r + .0006, h * .62)], 9, 2), farbig(q, deckel, [(r * .88, h * .81), (r * .90, h * .83), (r * .90, h - .002), (.0005, h)], 16)
    return q


def rollen(key, nx=2, nz=2, r=.055, l=.10, tief=2):
    """Papierrollen in Folie: Block mit Bild vorn."""
    w, h, d = nx * 2 * r, nz * l, tief * 2 * r
    q = Netz().rbox((0, 0, h / 2), (w - .002, d - .002, h - .002), "papier", .03, 3)
    aufdruck(q, key, -w / 2 + .008, .012, w / 2 - .008, h - .012, -d / 2 - .001, "ware_folie")
    for i in range(nx):
        q.revolve([(.018, .001), (.050, .001), (.054, -.006)], "karton", 14, "z", (-w / 2 + r + i * 2 * r, -d / 2 + r, h))
    return q


def riegel(key, w=.13, d=.032):
    """Liegend, leicht geneigt im Aufsteller."""
    q = Netz().rbox((0, 0, .009), (w - .012, d, .016), "papier", .006, 1)
    liegend(q, key, -w / 2, -d / 2 - .002, w / 2, d / 2 + .002, .0185, "ware_folie")
    return q


def liegt_flach(netz, d):
    """Packung auf den Rücken legen (Tiefkühltruhe)."""
    return Netz().add(netz, at(0, 0, d / 2, 0, -HALF) @ at(0, 0, 0))


PACK = {}


def p_(name, fn, w, d, h, stapel=1):
    PACK[name] = (fn, w, d, h, stapel)


for _k in ("muesli_beere", "muesli_schoko", "muesli_honig"):
    p_(_k, lambda k=_k: kasten(k, .19, .29, .065), .195, .07, .29)
p_("fusilli", lambda: kasten("fusilli", .125, .20, .06), .13, .065, .20), p_("reis", lambda: kasten("reis", .115, .19, .06), .12, .065, .19), p_("kekse", lambda: kasten("kekse", .19, .135, .05), .195, .055, .135, 2)
for _k in ("tee", "tee_beere"):
    p_(_k, lambda k=_k: kasten(k, .15, .095, .07), .155, .075, .095, 3)
p_("kuchen", lambda: kasten("kuchen", .19, .14, .06), .195, .065, .14, 2), p_("waschpulver", lambda: kasten("waschpulver", .23, .28, .12), .235, .125, .28), p_("tuecher", lambda: kasten("tuecher", .23, .115, .12), .235, .125, .115, 2)
for _k in ("schoko_vm", "schoko_nuss", "schoko_beere"):
    p_(_k, lambda k=_k: kasten(k, .165, .082, .012), .17, .014, .082, 2)
for _k in ("d_tomate", "d_erbsen", "d_mais", "d_birne"):
    p_(_k, lambda k=_k: dose(k), .077, .077, .11, 2)
for _k in ("d_cola", "d_orange", "d_zitrone", "d_bier", "d_kaffee"):
    p_(_k, lambda k=_k: getraenkedose(k), .069, .069, .122, 2)
p_("d_energy", lambda: getraenkedose("d_energy", .029, .155), .062, .062, .155)
for _k, _i, _d in (("f_wasser", "wasser", "blau"), ("f_wasser2", "wasser2", "gruen"), ("f_cola", "cola", "rot"), ("f_orange", "orangensaft", "orange")):
    p_(_k, lambda k=_k, i=_i, d=_d: pet(k, i, d), .09, .09, .31)
p_("f_apfel", lambda: glasflasche("f_apfel", "apfelsaft", "rot", .042, .29), .088, .088, .29), p_("f_oel", lambda: glasflasche("f_oel", "oel", "schwarz", .034, .28), .072, .072, .28)
p_("f_ketchup", lambda: spender("f_ketchup", "ketchup", "weiss", .075, .05, .20), .08, .055, .20)
for _k, _i, _d in (("f_shampoo", "kiwi", "weiss"), ("f_dusch", "beere", "weiss"), ("f_spuel", "limette", "blau")):
    p_(_k, lambda k=_k, i=_i, d=_d: spender(k, i, d), .08, .05, .21)
p_("f_weich", lambda: kanister("f_weich", "lila", "blau", .15, .09, .27), .155, .095, .27), p_("f_motoroel", lambda: kanister("f_motoroel", "petrol", "koralle", .13, .08, .24), .135, .085, .24), p_("f_scheibe", lambda: kanister("f_scheibe", "scheibe", "gelb"), .195, .135, .28)
for _k in ("k_milch", "k_milch_l", "k_orange", "k_multi"):
    p_(_k, lambda k=_k: kasten(k, .072, .225, .072, schraeg=.040), .076, .076, .235)
for _k in ("b_chips_p", "b_chips_s", "b_chips_z"):
    p_(_k, lambda k=_k: tuete(k, .20, .27, .085), .195, .08, .27)
for _k in ("b_kaffee", "b_kaffee2", "b_mehl", "b_zucker"):
    p_(_k, lambda k=_k: tuete(k, .105, .17, .07, True, "ware"), .108, .072, .17)
p_("b_penne", lambda: tuete("b_penne", .14, .21, .06, True), .142, .065, .21), p_("b_gummi", lambda: tuete("b_gummi", .16, .20, .045), .162, .05, .20), p_("b_toast", lambda: tuete("b_toast", .19, .24, .11), .192, .11, .24)
for _k in ("b_erbsen", "b_beeren"):
    p_(_k, lambda k=_k: tuete(k, .20, .25, .06), .205, .065, .25)
for _k in ("j_erdbeer", "j_blau", "j_banane"):
    p_(_k, lambda k=_k: becher_ware(k), .079, .079, .085, 2)
p_("t_butter", lambda: kasten("t_butter", .125, .062, .085), .13, .09, .062, 3)
for _k, _i, _d in (("g_erdbeer", "marm_rot", "rot"), ("g_orange", "marm_orange", "orange"), ("g_pesto", "sugo", "gold")):
    p_(_k, lambda k=_k, i=_i, d=_d: glas_ware(k, i, d), .076, .076, .11, 2 if _k != "g_pesto" else 1)
for _k in ("p_kaese", "p_lachs"):
    p_(_k, lambda k=_k: kasten(k, .17, .13, .02, "ware_folie"), .175, .026, .13)
p_("klo", lambda: rollen("klo"), .225, .225, .20, 2), p_("kueche", lambda: rollen("kueche", 2, 1, .055, .24, 1), .225, .115, .24)
p_("fisch", lambda: kasten("fisch", .19, .14, .04), .195, .045, .14, 2), p_("pizza", lambda: kasten("pizza", .26, .26, .03), .265, .034, .26), p_("pizza_kaese", lambda: kasten("pizza_kaese", .26, .26, .03), .265, .034, .26)
p_("eis", lambda: kasten("eis", .17, .105, .12), .175, .125, .105, 2), p_("torte", lambda: kasten("torte", .21, .147, .09), .215, .095, .147, 2)
for _k in ("r_nuss", "r_schoko", "r_kokos"):
    p_(_k, lambda k=_k: riegel(k), .135, .038, .018, 3)
p_("kaugummi", lambda: riegel("kaugummi", .085, .035), .09, .04, .018, 3)


def fuelle(H, T, w, tief, hoch, sorten, seed=0, reihen=2, luecken=.10, schatten=True):
    """Regalboden füllen. T: Mitte der Vorderkante auf dem Boden, Ware reicht nach +y; hoch: Platz bis zum nächsten Boden."""
    r = random.Random(seed * 7919 + 13)
    T = np.asarray(T, float)
    L = [s for s in sorten if PACK[s][3] < hoch - .01]
    if not L:
        return
    x, i = -w / 2 + .01, seed % len(L)
    while True:
        fn, a, d, h, st = PACK[L[i % len(L)]]
        n = max(1, round(r.uniform(.24, .42) / a))
        n = min(n, int((w / 2 - x) / a))
        if n < 1:
            kurz = [s for s in L if PACK[s][1] <= w / 2 - x]
            if not kurz:
                return
            fn, a, d, h, st = PACK[kurz[0]]
            i = L.index(kurz[0])
            n = 1
        name = "ware_" + L[i % len(L)]
        lagen = max(1, min(st, int((hoch - .02) / h)))
        for k in range(n):
            nr = min(max(reihen, round(.16 / d)), int(tief / d), 5)
            weg = r.random()
            for j in range(nr):
                if j == 0 and weg < luecken:
                    continue
                for l in range(lagen):
                    if l == lagen - 1 and l and (j == 0 and weg < .28):
                        continue
                    H.viel(name, fn, T @ at(x + (k + .5) * a + r.uniform(-.0015, .0015), .012 + (j + .5) * d + r.uniform(0, .004), l * h, r.uniform(-.03, .03)))
        x += n * a + .008
        i += 1


# ---- Obst und Gemüse ----------------------------------------------------------------------------------------------------------------------
_scan = {}


def scan(modell, dreiecke, teil=0, groesse=None):
    """Poly-Haven-Modell laden, vereinfachen und als Netz mit Material scan_<modell> liefern; Boden bei z = 0, Mitte bei 0/0."""
    k = (modell, dreiecke, teil, groesse)
    if k in _scan:
        return Netz().add(_scan[k])
    alt = set(bpy.data.objects)
    import glob
    bpy.ops.import_scene.gltf(filepath=glob.glob(f"{MODELLE}/{modell}/*.gltf")[0])
    neu = [o for o in bpy.data.objects if o not in alt]
    o = sorted([o for o in neu if o.type == "MESH"], key=lambda o: o.name)[teil]
    bpy.context.view_layer.update()
    me = o.data.copy()
    me.transform(o.matrix_world)
    t = bpy.data.objects.new("scan_tmp", me)
    bpy.context.scene.collection.objects.link(t)
    m = t.modifiers.new("d", "DECIMATE")
    m.ratio = min(1, dreiecke / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    e = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    e.calc_loop_triangles()
    U = e.uv_layers.active.data
    c = np.array([v.co for v in e.vertices])
    if groesse:                                                  # größtes Maß in Metern
        c = c * groesse / float((c.max(0) - c.min(0)).max())
    mi, ma = c.min(0), c.max(0)
    off = np.array([(mi[0] + ma[0]) / 2, (mi[1] + ma[1]) / 2, mi[2]])
    P, N, UV, F = [], [], [], []
    for tr in e.loop_triangles:
        F.append((len(P), len(P) + 1, len(P) + 2))
        for v, l in zip(tr.vertices, tr.loops):
            P.append(tuple(c[v] - off)), N.append(tuple(e.vertices[v].normal)), UV.append(tuple(U[l].uv))
    q = Netz()
    q.raw(P, N, UV, F, "scan_" + modell)
    for x in neu + [t]:
        bpy.data.objects.remove(x, do_unlink=True)
    _scan[k] = q
    return Netz().add(q)


def rund(r, mat, n=12, m=8, form=1.0, delle=.0, stiel=None, rippen=0):
    """Frucht als Drehkörper; form streckt nach oben, delle drückt die Pole ein."""
    P = []
    for i in range(m + 1):
        t = math.pi * i / m
        P.append((max(.0005, r * math.sin(t)), r * form * (1 + (-math.cos(t)) * (1 - delle * math.exp(-(math.sin(t) * 3.2) ** 2)))))
    q = Netz().revolve(P, mat, n, "z")
    if stiel:
        z = 2 * r * form * (1 - delle / 2)
        for k in range(5):
            a = TAU * k / 5
            q.add(Netz().rbox((r * .28, 0, 0), (r * .5, r * .13, .0015), stiel, .0005, 1), at(0, 0, z + .001, a, 0, -.15))
        q.tube([(0, 0, z - .002), (.002, 0, z + r * .22)], r * .06, stiel, 6)
    return q


def kopf(mat, r=.10, lagen=3, seed=1):
    """Salat- oder Kohlkopf aus gewellten Blättern."""
    q = Netz()
    rr = random.Random(seed)
    for l in range(lagen):
        n = 7 - l
        for k in range(n):
            a = TAU * (k + .5 * l) / n + rr.uniform(-.15, .15)
            w = r * (1.15 - .22 * l)
            G = []
            for i in range(6):
                v = i / 5
                R = r * (1 - .27 * l) * math.sin(.35 + v * (1.5 - .1 * l)) * (1.05 if l == 0 else 1)
                z = r * (.06 + v * (1.05 + .15 * l))
                G.append([((R + .010 * math.sin(j * 2.1 + k) * v) * math.cos(a + (j - 3) / 6 * w / r * (1.15 - .5 * v * v)), (R + .010 * math.sin(j * 2.1 + k) * v) * math.sin(a + (j - 3) / 6 * w / r * (1.15 - .5 * v * v)), z + .010 * math.cos(j * 1.9 + k * 2) * v) for j in range(7)])
            q.grid(G, mat), q.grid(G, mat, flip=True)
    return q


def lang(mat, L=.20, r=.012, spitz=True, gruen=None, n=9, krumm=.0):
    """Möhre, Gurke, Lauch: liegend entlang y."""
    ps = [(-.5, .55), (-.47, .9), (-.2, 1.0), (.1, .92), (.35, .72 if spitz else .96), (.47, .28 if spitz else .8), (.5, .06 if spitz else .3)]
    q = Netz().loft([[(r * s * math.cos(t) + krumm * (u * u) * L, u * L, r + r * s * math.sin(t)) for t in np.linspace(0, TAU, n + 1)[:-1]] for u, s in ps], mat)
    if gruen:
        for k in range(5):
            q.tube([(0, -.5 * L, r), ((k - 2) * .010, -.5 * L - .05, r + .012), ((k - 2) * .022, -.5 * L - .10, r + .004)], [.0025, .002, .001], gruen, 5)
    return q


def paprika(mat):
    q = Netz()
    L = lambda k, z: [((k + .10 * k * math.cos(4 * t)) * math.cos(t), (k + .10 * k * math.cos(4 * t)) * math.sin(t), z) for t in np.linspace(0, TAU, 25)[:-1]]
    q.loft([L(.004, .012), L(.022, .0), L(.032, .018), L(.039, .055), L(.040, .075), L(.030, .092), L(.012, .086)], mat)
    q.tube([(0, 0, .083), (.003, 0, .098), (.010, 0, .108)], [.007, .005, .006], "blatt_dunkel", 7)
    return q


OBST = {  # Name: (Funktion, Abstand x, Abstand y, Lagen, Kippen)
    "apfel": (lambda: scan("food_apple_01", 240), .078, .078, 2, 1), "birne": (lambda: scan("food_pears_asian_01", 260), .085, .085, 2, 1), "zitrone": (lambda: scan("lemon", 200), .075, .062, 3, 1), "limette": (lambda: scan("food_lime_01", 200), .06, .056, 3, 1),
    "kiwi": (lambda: scan("food_kiwi_01", 200), .065, .055, 3, 1), "avocado": (lambda: scan("food_avocado_01", 240), .078, .10, 2, 1), "granatapfel": (lambda: scan("food_pomegranate_01", 300), .10, .10, 2, 1), "zwiebel": (lambda: scan("yellow_onion", 220), .08, .08, 2, 1),
    "suesskartoffel": (lambda: scan("sweet_potato", 260), .085, .15, 2, .5), "ingwer": (lambda: scan("food_ginger_01", 300, 0, .13), .13, .10, 2, .5), "litschi": (lambda: scan("food_lychee_01", 160, 0, .04), .042, .042, 3, 1), "banane": (lambda: scan("bananas", 900), .20, .19, 2, .2),
    "orange": (lambda: rund(.038, "obst_orange", 14, 9, .97, .12, None), .078, .078, 2, 1), "tomate": (lambda: rund(.034, "obst_tomate", 14, 9, .84, .30, "blatt_dunkel"), .070, .070, 2, .15), "kartoffel": (lambda: rund(.034, "obst_kartoffel", 10, 7, .78), .070, .070, 3, 1),
    "gurke": (lambda: lang("obst_gurke", .32, .021, False), .046, .34, 3, .06), "moehre": (lambda: lang("obst_moehre", .19, .015, True, "blatt_hell"), .036, .22, 3, .10), "lauch": (lambda: lang("blatt_hell", .42, .018, False), .040, .42, 3, .05),
    "salat": (lambda: kopf("blatt_salat", .105), .22, .21, 1, .15), "rotkohl": (lambda: kopf("obst_rotkohl", .09), .19, .19, 1, .15), "kohl": (lambda: kopf("blatt_hell", .095), .20, .20, 1, .15),
    "paprika_rot": (lambda: paprika("obst_tomate"), .088, .088, 2, .5), "paprika_gelb": (lambda: paprika("obst_paprika_gelb"), .088, .088, 2, .5), "paprika_gruen": (lambda: paprika("obst_gurke"), .088, .088, 2, .5)}


def kiste(w=.60, d=.40, h=.14, mat="kiste_gruen"):
    """Klappkiste mit Griffschlitzen, oben offen."""
    q = Netz().rbox((0, 0, .008), (w - .01, d - .01, .012), mat, .003, 1)
    for x0, y0, a, b in ((0, -d / 2 + .008, w, .014), (0, d / 2 - .008, w, .014), (-w / 2 + .008, 0, .014, d - .02), (w / 2 - .008, 0, .014, d - .02)):
        q.rbox((x0, y0, .030), (a, b, .055), mat, .003, 1), q.rbox((x0, y0, h - .018), (a, b, .036), mat, .003, 1)
        n = 6 if a > b else 4
        for k in range(n + 1):
            u = (k / n - .5) * (max(a, b) - .03)
            q.rbox((x0 + (u if a > b else 0), y0 + (0 if a > b else u), h / 2), (.028 if a > b else 0.012, .012 if a > b else .028, h - .02), mat, .002, 1)
    return q


def obstkiste(H, T, sorte, seed=1, w=.60, d=.40, h=.14, mat="kiste_gruen"):
    """Kiste voller Ware."""
    T = np.asarray(T, float)
    H.viel(f"kiste_{mat}_{round(w * 100)}", lambda: kiste(w, d, h, mat), T)
    fn, dx, dy, lagen, kipp = OBST[sorte]
    r = random.Random(seed)
    if sorte in ("litschi", "limette", "kiwi", "kartoffel", "zitrone", "moehre", "gurke", "lauch"):   # Füllboden, damit unten nichts Leeres zu sehen ist
        z0 = h - .035 - lagen * .012
    else:
        z0 = max(.015, h - .075)
    H.viel(f"kistenboden_{round(w * 100)}", lambda: Netz().rbox((0, 0, 0), (w - .035, d - .035, .006), "karton", .001, 1), T @ at(0, 0, z0 - .004))
    for l in range(lagen):
        nx, ny = max(1, int((w - .05 - (dx * .5 if l % 2 else 0)) / dx)), max(1, int((d - .04 - (dy * .5 if l % 2 else 0)) / dy))
        for i in range(nx):
            for j in range(ny):
                if l == lagen - 1 and r.random() < .22:
                    continue
                k = kipp
                H.viel("obst_" + sorte, fn, T @ at((i - (nx - 1) / 2) * dx + r.uniform(-.004, .004), (j - (ny - 1) / 2) * dy + r.uniform(-.004, .004), z0 + l * dx * (.62 if kipp >= 1 else .55 if lagen > 1 else 0), r.uniform(-math.pi, math.pi) if kipp >= 1 else r.uniform(-1, 1) * kipp, r.uniform(-.5, .5) * k, r.uniform(-.5, .5) * k))


def schale(sorte):
    """Klare Schale mit Erdbeeren, Heidelbeeren oder Trauben."""
    q = Netz()
    r = random.Random(3)
    if sorte == "erdbeere":
        def f(q, M):
            b = Netz().revolve([(.0005, 0), (.009, .006), (.0145, .018), (.0125, .028), (.0005, .031)], "obst_erdbeere", 9, "z")
            for k in range(5):
                b.add(Netz().rbox((.006, 0, 0), (.012, .005, .001), "blatt_hell", .0004, 1), at(0, 0, .0305, TAU * k / 5, 0, .2))
            q.add(b, M)
        for l in range(2):
            for i in range(5):
                for j in range(3):
                    f(q, at(-.062 + i * .031 + r.uniform(-.004, .004), -.034 + j * .034, .006 + l * .022, r.uniform(0, 6), r.uniform(-1, 1), r.uniform(-1, 1)))
    else:
        k = .0078 if sorte == "heidelbeere" else .011
        n = int(.075 / k)
        for l in range(3 if k < .01 else 2):
            for i in range(n):
                for j in range(int(n * .62)):
                    if l < (2 if k < .01 else 1) and 0 < i < n - 1 and 0 < j < int(n * .62) - 1:
                        continue
                    q.add(Netz().revolve([(max(.0003, k * math.sin(t)), -k * math.cos(t)) for t in np.linspace(0, math.pi, 5)], "obst_heidelbeere" if k < .01 else "obst_traube", 7, "z"), at(-.072 + i * k * 2 + r.uniform(-.001, .001), -.045 + j * k * 2, k + .004 + l * k * 1.6))
    a, d, h = .175, .115, .055
    for e in (-1, 1):
        q.flat([(-a / 2, e * d / 2, 0), (a / 2, e * d / 2, 0), (a / 2, e * d / 2, h), (-a / 2, e * d / 2, h)], "folie_klar", n=(0, e, 0)), q.flat([(e * a / 2, -d / 2, 0), (e * a / 2, d / 2, 0), (e * a / 2, d / 2, h), (e * a / 2, -d / 2, h)], "folie_klar", n=(e, 0, 0))
    q.tube([(-a / 2, -d / 2, h), (a / 2, -d / 2, h), (a / 2, d / 2, h), (-a / 2, d / 2, h), (-a / 2, -d / 2, h)], .0018, "folie_klar", 5, False)
    aufdruck(q, "f:gruen", -.045, .012, .045, .038, -d / 2 - .0008, "ware")
    return q


# ---- Regale und Kühlmöbel ---------------------------------------------------------------------------------------------------------------------
def preisleiste(q, w, z, y, seed=0, farbe="papier"):
    """Schiene mit Preisschildern an der Vorderkante eines Bodens."""
    q.add(Netz().rbox((0, 0, 0), (w - .01, .006, .038), "geraet_weiss", .001, 1), at(0, y - .004, z, 0, -.12))
    r = random.Random(seed)
    x = -w / 2 + .10
    while x < w / 2 - .06:
        m = "zettel_gelb" if r.random() < .16 else farbe
        q.add(Netz().rbox((0, 0, 0), (.062, .002, .032), m, .0005, 1).rbox((.010, -.0012, .002), (.028, .001, .012), "schrift_dunkel", .0002, 1).rbox((-.020, -.0012, .007), (.016, .001, .003), "schrift_dunkel", .0002, 1), at(x, y - .0085, z, 0, -.12))
        x += r.uniform(.14, .24)


def regalmodul(w=1.2, h=2.0, d=.46, zs=(.16, .56, .93, 1.27, 1.60), seed=0, kopf_=False, ruecken="regal_ruecken"):
    q = Netz().rbox((0, d / 2 + .02, .07), (w, d - .04, .14), "gestell_schwarz", .004, 1)
    q.rbox((0, d - .012, h / 2 + .05), (w, .018, h - .10), ruecken, .002, 1), q.rbox((0, d - .012, h + .005), (w, .03, .02), "gestell_schwarz", .003, 1)
    for x in (-w / 2, w / 2):
        q.rbox((x, d - .035, h / 2), (.03, .05, h), "gestell_schwarz", .003, 1)
    for i, z in enumerate(zs):
        t = d if i == 0 else d - .06 - .03 * (i > 2)
        q.rbox((0, d - t / 2 - .01, z - .012), (w - .004, t - .02, .022), "regal_boden", .003, 1), preisleiste(q, w, z - .014, d - t, seed + i)
        if i:
            for x in (-w / 2 + .02, w / 2 - .02):
                extrude(q, [(0, z - .024), (-(t - .08), z - .024), (0, z - .10)], -.002, .002, "gestell_schwarz", at(x, d - .03, 0, -HALF) @ at(0, 0, 0, math.pi), .0005)
    return q


def regal_voll(H, T, sorten, seed=1, w=1.2, h=2.0, d=.46, zs=(.16, .56, .93, 1.27, 1.60), licht=False, luecken=.10):
    """Ein Regalmodul mit Ware. sorten: Liste je Boden (oder eine Liste für alle)."""
    T = np.asarray(T, float)
    H.viel(f"regalmodul_{seed % 3}_{round(w * 100)}_{round(h * 100)}_{len(zs)}", lambda: regalmodul(w, h, d, zs, seed % 3), T), wand_T(H, T, -w / 2, 0, 0, w / 2, d, h)
    for i, z in enumerate(zs):
        t = d if i == 0 else d - .06 - .03 * (i > 2)
        so = sorten[i % len(sorten)] if isinstance(sorten[0], (list, tuple)) else sorten
        fuelle(H, T @ at(0, d - t, z), w - .02, t - .05, (zs[i + 1] - z - .04) if i + 1 < len(zs) else .42, so, seed * 5 + i, luecken=luecken)


def kuehlregal(w=1.25, h=2.15, d=.72, zs=(.30, .68, 1.02, 1.34, 1.64), seed=0, rahmen="gestell_schwarz"):
    """Kühlregal mit zwei Glastüren: Gehäuse, Böden, senkrechte Leuchten."""
    q = Netz().rbox((0, d / 2, .13), (w, d - .04, .22), rahmen, .006, 1)
    for k in range(5):
        q.rbox((0, .012, .06 + k * .035), (w - .1, .012, .010), "gestell_grau", .002, 1)
    q.rbox((0, d - .03, h / 2 + .1), (w, .05, h - .2), "regal_ruecken_kalt", .004, 1), q.rbox((0, d / 2, h - .09), (w, d, .18), rahmen, .008, 1), q.rbox((0, d / 2 + .02, h - .185), (w - .04, d - .10, .012), "regal_ruecken_kalt", .002, 1)
    for i, z in enumerate(zs):
        q.rbox((0, d / 2 + .06, z - .012), (w - .05, d - .22, .018), "regal_boden", .003, 1), preisleiste(q, w - .05, z - .014, .19, seed + i)
    for x in (-w / 2 + .022, 0, w / 2 - .022):
        q.rbox((x, .115, (h + .08) / 2), (.020, .020, h - .42), "led_feld", .004, 1)
    return q


def kuehltuer(w=1.25, h=2.15, rahmen="gestell_schwarz"):
    q = Netz()
    for e in (-1, 1):
        x = e * w / 4
        for a, b, c, f in ((x - w / 4 + .02, h / 2 + .03, .028, h - .42), (x + w / 4 - .02, h / 2 + .03, .028, h - .42)):
            q.rbox((a, .03, b), (c, .032, f), rahmen, .004, 1)
        for z in (.255, h - .195):
            q.rbox((x, .03, z), (w / 2 - .012, .032, .034), rahmen, .004, 1)
        q.tube([(x - e * (w / 4 - .05) , .012, .95), (x - e * (w / 4 - .05), -.022, .97), (x - e * (w / 4 - .05), -.022, 1.38), (x - e * (w / 4 - .05), .012, 1.40)], .009, "stahl_gebuerstet", 8)
    return q


def kuehl_voll(H, T, sorten, seed=1, w=1.25, h=2.15, d=.72, zs=(.30, .68, 1.02, 1.34, 1.64), tueren=True):
    T = np.asarray(T, float)
    H.viel(f"kuehlregal_{round(w * 100)}_{seed % 2}", lambda: kuehlregal(w, h, d, zs, seed % 2), T), wand_T(H, T, -w / 2, 0, 0, w / 2, d, h)
    if tueren:
        H.viel(f"kuehltuer_{round(w * 100)}", lambda: kuehltuer(w, h), T)
        H.viel(f"kuehlscheibe_{round(w * 100)}", lambda: Netz().flat([(-w / 2 + .03, .026, .27), (w / 2 - .03, .026, .27), (w / 2 - .03, .026, h - .21), (-w / 2 + .03, .026, h - .21)], "glas_klar", n=(0, -1, 0)), T)
    for i, z in enumerate(zs):
        so = sorten[i % len(sorten)] if isinstance(sorten[0], (list, tuple)) else sorten
        fuelle(H, T @ at(0, .19, z), w - .10, d - .26, (zs[i + 1] - z - .04) if i + 1 < len(zs) else h - .22 - z, so, seed * 5 + i, luecken=.06)


def truhe(w=2.0, d=.95, h=.88, farbe="geraet_weiss"):
    q = Netz()
    for x0, y0, a, b in ((0, -d / 2 + .035, w, .07), (0, d / 2 - .035, w, .07), (-w / 2 + .035, 0, .07, d - .12), (w / 2 - .035, 0, .07, d - .12)):
        q.rbox((x0, y0, .12 + (h - .12) / 2), (a, b, h - .12), farbe, .015, 2)
    q.rbox((0, 0, .06), (w - .06, d - .06, .12), "gestell_schwarz", .006, 1), q.rbox((0, 0, .44), (w - .12, d - .12, .02), "regal_ruecken_kalt", .003, 1)
    for e in (-1, 1):
        q.rbox((0, e * (d / 2 + .004), h * .56), (w - .02, .010, .10), "band_eisblau", .003, 1), q.rbox((0, e * (d / 2 - .03), h + .006), (w, .05, .016), "gestell_schwarz", .004, 1), q.rbox((e * (w / 2 - .03), 0, h + .006), (.05, d - .06, .016), "gestell_schwarz", .004, 1)
        q.rbox((e * w / 4, 0, h + .020 + .006 * e), (.03, d - .10, .018), "gestell_schwarz", .004, 1), q.rbox((e * .05, 0, h + .020 + .006 * e), (.026, d - .10, .018), "gestell_schwarz", .004, 1)
        q.rbox((0, e * (d / 2 - .085), h - .05), (w - .16, .012, .016), "led_feld", .003, 1)
    return q


def truhe_voll(H, T, sorten, seed=1, w=2.0, d=.95, h=.88):
    T = np.asarray(T, float)
    H.viel(f"truhe_{round(w * 100)}", lambda: truhe(w, d, h), T), wand_T(H, T, -w / 2, -d / 2, 0, w / 2, d / 2, h)
    for e in (-1, 1):
        H.viel(f"truhenglas_{round(w * 100)}", lambda: Netz().flat([(-w / 4 - .02, -d / 2 + .05, 0), (w / 4 + .02, -d / 2 + .05, 0), (w / 4 + .02, d / 2 - .05, 0), (-w / 4 - .02, d / 2 - .05, 0)], "glas_klar", n=(0, 0, 1)), T @ at(e * w / 4.2, 0, h + .018 + .006 * e))
    r = random.Random(seed)
    x, i = -w / 2 + .09, seed
    while x < w / 2 - .14:
        s = sorten[i % len(sorten)]
        fn, a, t, hh, st = PACK[s]
        if x + a > w / 2 - .07:
            break
        for sy in (-1, 1):                                       # liegend, von beiden Seiten lesbar
            s2 = sorten[(i + (sy > 0)) % len(sorten)]
            f2, a2, t2, h2, _ = PACK[s2]
            if a2 > a + .02:
                f2, a2, t2, h2, s2 = fn, a, t, hh, s
            ny = max(1, int((d / 2 - .09) / h2))
            for j in range(ny):
                for l in range(min(7, r.randint(int(.10 / t2) + 1, int(.22 / t2) + 1))):
                    H.viel("ware_" + s2, f2, T @ at(x + a / 2, sy * (.012 + (j + .5) * h2), .452 + l * t2 + t2 / 2, 0 if sy < 0 else math.pi) @ at(r.uniform(-.004, .004), 0, 0, r.uniform(-.03, .03), -HALF) @ at(0, 0, -h2 / 2))
        x += a + .012
        i += 1
