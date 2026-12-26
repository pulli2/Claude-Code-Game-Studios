"""Gemeinsamer Baukasten für Polizei, Feuerwehr und Krankenhaus: Fassaden, Türen, Decken, Büro- und Technikmöbel.

Baut auf dem Baukasten des Bahnhofs auf (`../../stadt-bahnhof/blender`). Koordinaten: x Osten, y Norden, z hoch; der Ursprung jedes
Gebäudes ist die Mitte seines Grundstücks, damit sich die Szene als Ganzes versetzen lässt. Möbel: Blick und Bedienseite nach -y.
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "stadt-bahnhof", "blender"))
import bahnkern  # noqa: E402
from bahnhof import *  # noqa: E402,F401,F403

bahnkern.HERE = HIER                                            # Schriften liegen in diesem Ordner
FETT, HALB, NORMAL = "Barlow-Bold", "Barlow-SemiBold", "Barlow-Medium"
SORTEN = {"flower_gazania": "abcdefgh", "flower_empodium": "abcde"}   # diese Modelle enthalten mehrere Pflanzen nebeneinander


class Bau(bahnkern.Bau):
    def ding(self, n, x, y, z=0, deg=0, **o):
        """Wie im Bahnhof; aus Pflanzensammlungen wird je Stelle eine einzelne Staude genommen."""
        if n in SORTEN and "only" not in o:
            o["only"] = ["_%s_LOD0" % SORTEN[n][int(abs(x * 31 + y * 17) * 10) % len(SORTEN[n])]]
        super().ding(n, x, y, z, deg, **o)


def quad(q, x0, z0, x1, z1, y, mat, uv=((0, 0), (1, 1)), n=(0, -1, 0)):
    """Rechteck in der xz-Ebene mit UV 0..1 (Bilder, Schirme)."""
    (a, c), (e, f) = uv
    q.raw([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [n] * 4, [(a, c), (e, c), (e, f), (a, f)], [(0, 1, 2), (0, 2, 3)], mat)
    return q


# ---- Hülle ------------------------------------------------------------------------------------------------------------
class Zimmer:
    """Sammelt Scheiben mit Zimmer dahinter (raum.gdshader): zweite UV = Fensterfeld und Höhe im Geschoss."""

    def __init__(self):
        self.liste = {}

    def scheibe(self, T, x0, x1, z0, z1, y, boden, feld0, breite, mat):
        P = [(np.asarray(T) @ np.array([a, y, c, 1.0]))[:3] for a, c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        n = np.asarray(T)[:3, :3] @ np.array([0, -1.0, 0])
        U = [(feld0 + a / breite, c - boden) for a, c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        self.liste.setdefault(mat, []).append((P, n, U))

    def fertig(self, H):
        for mat, l in self.liste.items():
            me = bpy.data.meshes.new("zimmer_" + mat)
            V = [tuple(p) for P, _, _ in l for p in P]
            me.from_pydata(V, [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(l))])
            me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
            for name in ("UVMap", "Raum"):
                uv = me.uv_layers.new(name=name)
                uv.data.foreach_set("uv", np.array([u for _, _, U in l for u in U], "f").ravel())
            me.normals_split_custom_set_from_vertices([tuple(n) for _, n, _ in l for _ in range(4)])
            H.B.put("fest_bau_zimmer_" + mat, me)


def alufenster(H, T, c, w, u, h, tief=.16, mat="alu_anthrazit", teilung=1, glas=None, kipp=None):
    """Aluminiumfenster: Rahmen, Pfosten, Dichtung, Fensterblech außen. glas None = Scheibe kommt aus Zimmer."""
    def netz():
        q = Netz()
        R = rechteck(-w / 2, 0, w / 2, h)
        extrude(q, R, -.05, .05, mat, None, .006, holes=[rechteck(-w / 2 + .06, .06, w / 2 - .06, h - .06)])
        for i in range(1, teilung):
            q.rbox((-w / 2 + w * i / teilung, 0, h / 2), (.07, .10, h - .1), mat, .006, 1)
        if kipp:
            q.rbox((0, 0, kipp), (w - .1, .09, .06), mat, .006, 1)
        for i in range(teilung):                                 # Dichtung und Flügelrahmen
            a, e = -w / 2 + w * i / teilung + .055, -w / 2 + w * (i + 1) / teilung - .055
            for z in (.075, h - .075):
                q.rbox(((a + e) / 2, -.02, z), (e - a, .045, .035), mat, .004, 1)
            for x in (a + .015, e - .015):
                q.rbox((x, -.02, h / 2), (.03, .045, h - .15), mat, .004, 1)
            q.rbox((e - .02, .055, h * .45), (.02, .03, .13), "stahl_gebuerstet", .005, 1)
        q.rbox((0, -tief - .02, -.015), (w + .02, .16 + tief, .03), mat, .008, 1)
        return q
    M = np.asarray(T) @ at(c, tief + .05, u)
    H.viel(f"bau_alu_{round(w * 100)}_{round(h * 100)}_{teilung}_{mat}_{round(tief * 100)}_{round((kipp or 0) * 100)}", netz, M)
    if glas:
        H.viel(f"bau_aluscheibe_{round(w * 100)}_{round(h * 100)}_{glas}", lambda: Netz().flat([(a, 0, b) for a, b in rechteck(-w / 2 + .05, .05, w / 2 - .05, h - .05)], glas, n=(0, -1, 0)), M)


def fassade(H, Z, p0, p1, z0, z1, t, ma, mi, fenster=(), loecher=(), raum="raum_wache", breite=3.6, innen=None, koll=True):
    """Außenwand mit Fenstern. fenster: [(mitte, w, u, h, teilung, boden|None, kipp)]; boden None = klares Glas zu echtem Raum."""
    ls = [loch(f[0], f[1], f[2], f[3]) for f in fenster] + list(loecher)
    T = mauer(H, "bau_wand", p0, p1, z0, z1, t, ma, mi, ls, innen=innen, koll=koll)
    for f in fenster:
        c, w, u, h, teil, boden_z = f[:6]
        alufenster(H, T, c, w, u, h, .14, teilung=teil, glas="glas_klar" if boden_z is None else None, kipp=f[6] if len(f) > 6 else None)
        if boden_z is not None:
            k = round((abs(p0[0]) * 3.1 + abs(p0[1]) * 7.7 + boden_z * 5.3)) % 60 + .5 - (c / breite) % 1
            Z.scheibe(T, c - w / 2 + .05, c + w / 2 - .05, u + .05, u + h - .05, .19, boden_z, k, breite, raum)
    return T


def glasfront(H, T, w, h, teilung, riegel=(), mat="alu_anthrazit", glas="glas_klar", tuer=None, koll=True):
    """Pfosten-Riegel-Fassade, Mitte unten bei T. tuer: (mitte, breite, höhe) bleibt offen."""
    b, g = H.z("bau_glasfront"), H.z("glasfront_scheiben")
    T = np.asarray(T)
    xs = [-w / 2 + w * i / teilung for i in range(teilung + 1)]
    zs = [0, *riegel, h]
    im = lambda x: tuer and abs(x - tuer[0]) < tuer[1] / 2 - .02
    for x in xs:
        u = tuer[2] if im(x) else 0
        b.add(Netz().rbox((x, .06, (u + h) / 2), (.06, .18, h - u), mat, .006, 1), T)
    for z in zs:
        zz = min(max(z, .04), h - .04)
        if z == 0 and tuer:
            for a, e in ((-w / 2, tuer[0] - tuer[1] / 2), (tuer[0] + tuer[1] / 2, w / 2)):
                if e - a > .05:
                    b.add(Netz().rbox(((a + e) / 2, .05, zz), (e - a, .14, .08), mat, .006, 1), T)
        else:
            b.add(Netz().rbox((0, .05, zz), (w, .14, .06 if 0 < z < h else .08), mat, .006, 1), T)
    for a, e in zip(xs, xs[1:]):
        for z, y in zip(zs, zs[1:]):
            if tuer and abs((a + e) / 2 - tuer[0]) < tuer[1] / 2 and y <= tuer[2] + .02:
                continue
            g.add(Netz().flat([(a + .02, .0, z + .02), (e - .02, .0, z + .02), (e - .02, .0, y - .02), (a + .02, .0, y - .02)], glas, n=(0, -1, 0)), T)
    if koll:
        if tuer:
            wand_T(H, T, -w / 2, -.02, 0, tuer[0] - tuer[1] / 2, .12, h)
            wand_T(H, T, tuer[0] + tuer[1] / 2, -.02, 0, w / 2, .12, h)
            wand_T(H, T, tuer[0] - tuer[1] / 2, -.02, tuer[2], tuer[0] + tuer[1] / 2, .12, h)
        else:
            wand_T(H, T, -w / 2, -.02, 0, w / 2, .12, h)


def automatiktuer(H, i, T, w=2.4, h=2.4, mat="alu_anthrazit", glas="glas_klar", streifen="folie_weiss"):
    """Zweiflügelige Schiebetür; öffnet von selbst (src/wache.gd). T: Mitte der Schwelle."""
    T = np.asarray(T, float)
    b = H.z("tueren")
    b.add(Netz().rbox((0, .02, h + .09), (w * 1.9, .20, .18), mat, .01, 1), T)
    b.add(Netz().rbox((0, -.10, h + .06), (.20, .06, .07), "flug_dunkel", .012), T)
    b.add(Netz().rbox((0, .02, .004), (w, .24, .008), "stahl_gebuerstet", .002, 1), T)
    p = (T @ np.array([0, 0, 0, 1]))[:3]
    for e in (-1, 1):
        q = Netz()
        pw = w / 2 + .02
        extrude(q, rechteck(-pw / 2, .015, pw / 2, h - .01), -.022, .022, mat, None, .004, holes=[rechteck(-pw / 2 + .055, .10, pw / 2 - .055, h - .08)])
        q.rbox((0, 0, h / 2), (pw - .09, .010, h - .16), glas, .002, 1)
        for z in (1.0, 1.55):
            for sd in (-1, 1):
                for k in range(int(pw / .10)):
                    q.rbox((-pw / 2 + .11 + k * .10, sd * .0065, z), (.05, .001, .05), streifen, .0004, 1)
        H.teil(f"stuer_{i}_{'l' if e < 0 else 'r'}", q, T @ at(e * pw / 2, .06, 0), art="auto", weg=[e * (pw - .06), 0, 0], gruppe=f"tuer_{i}", mitte=[round(float(v), 3) for v in p])


def zarge(b, T, w, h, t, mat="alu_anthrazit", br=.07):
    """Türumfassung aus Stahl um eine Öffnung in einer Wand der Dicke t (Wand reicht von y = 0 bis t)."""
    P = [(-w / 2 - br, 0), (-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0), (w / 2 + br, 0), (w / 2 + br, h + br), (-w / 2 - br, h + br)]
    extrude(b, P, -t - .012, .012, mat, T, .004)


def drehtuer(H, name, T, w=.98, h=2.1, t=.16, mat="tuer_eiche", rahmen="alu_anthrazit", glas=False, links=True, schild=None, text="Tür", zu=0.0, griff="stahl_gebuerstet"):
    """Tür in einer Innenwand (y 0..t). T: Mitte der Öffnung am Boden; geht nach +y auf."""
    T = np.asarray(T, float)
    zarge(H.z("zargen"), T, w, h, t, rahmen)
    s = -1 if links else 1
    dw = w - .012
    q = Netz()
    a = -s * dw / 2
    if glas == "voll":
        extrude(q, rechteck(a - dw / 2, .008, a + dw / 2, h - .006), -.022, .022, mat, None, .004, holes=[rechteck(a - dw / 2 + .09, .20, a + dw / 2 - .09, h - .09)])
        q.rbox((a, 0, (h + .11) / 2), (dw - .17, .008, h - .28), "glas_klar", .002, 1)
    elif glas:
        x = a - s * (dw / 2 - .22)
        extrude(q, rechteck(a - dw / 2, .008, a + dw / 2, h - .006), -.022, .022, mat, None, .004, holes=[rechteck(x - .09, 1.0, x + .09, 1.85)])
        extrude(q, rechteck(x - .11, .98, x + .11, 1.87), -.027, .027, rahmen, None, .003, holes=[rechteck(x - .088, 1.002, x + .088, 1.848)])
        q.rbox((x, 0, 1.425), (.17, .008, .84), "glas_klar", .002, 1)
    else:
        extrude(q, rechteck(a - dw / 2, .008, a + dw / 2, h - .006), -.022, .022, mat, None, .004)
    if glas != "voll":
        for sd in (-1, 1):                                       # Trittschutz
            q.rbox((a, sd * .0235, .16), (dw - .06, .003, .26), "stahl_gebuerstet", .001, 1)
    k = -s * (dw - .06)
    for sd in (-1, 1):
        q.rbox((k, sd * .026, 1.02), (.040, .008, .20), griff, .003, 1)
        q.tube([(k, sd * .028, 1.05), (k, sd * .068, 1.05), (k + s * .02, sd * .074, 1.05), (k + s * .13, sd * .074, 1.05)], .0095, griff, 10)
        q.revolve([(.0005, -.004), (.011, -.004), (.011, .004), (.0005, .004)], "flug_dunkel", 12, "y", (k, sd * .031, .965))
    for z in (.25, 1.05, 1.85):
        q.tube([(0, -.03, z - .045), (0, -.03, z + .045)], .009, griff, 8)
    H.teil(f"tuer_{name}", q, T @ at(s * dw / 2, t * .5, 0), art="dreh", grad=(-86 if links else 86) * -1, text=text, offen=zu)
    if schild:
        tuerschild(H, T @ at(-s * (w / 2 + .28), -.004, 1.52), schild)


def tuerschild(H, T, zeilen, w=.26, h=.13):
    b = H.z("schilder")
    q = Netz().rbox((0, -.006, 0), (w, .012, h), "stahl_gebuerstet", .003, 1)
    q.rbox((0, -.0125, .0), (w - .02, .002, h - .02), "schild_nacht", .0008, 1)
    z = zeilen if isinstance(zeilen, (list, tuple)) else [zeilen]
    for i, t in enumerate(z):
        text(q, t, HALB, .030 if i == 0 else .020, "schrift_weiss", at(-w / 2 + .02, -.0142, (.012 if len(z) > 1 else -.010) - i * .038), 0, "l")
    b.add(q, T)


def innenwand2(H, p0, p1, h, ma, mi, loecher=(), t=.16):
    return mauer(H, "bau_innen", p0, p1, 0, h, t, ma, mi, loecher, enden=(True, True))


def zimmerflaeche(H, x0, y0, x1, y1, h, bo, de="akustikdecke", licht=(), sockel="sockelleiste", tueren=(), e=1.0, r=7.0, z=0.0, warm=False, kante=True, fries=None):
    """Boden, Rasterdecke mit LED-Feldern und umlaufende Sockelleiste. tueren: (seite, von, bis) spart die Leiste aus."""
    b = H.z("bau_innen")
    if fries:                                                    # Material, Abstand von der Wand, Breite
        m, a, c = fries
        R = [rechteck(x0 + k, y0 + k, x1 - k, y1 - k) for k in (0, a, a + c)]
        for (o, i), f in zip(((0, 1), (1, 2)), (bo, m)):
            for k in range(4):
                P = [R[o][k], R[o][(k + 1) % 4], R[i][(k + 1) % 4], R[i][k]]
                b.flat([(p[0], p[1], z) for p in P], f, n=(0, 0, 1))
        b.flat([(p[0], p[1], z) for p in R[2]], bo, n=(0, 0, 1))
    else:                                                        # bo: ein Material oder Zonen (Material, x0, y0, x1, y1)
        for m, *R in ([(bo, x0, y0, x1, y1)] if isinstance(bo, str) else bo):
            b.flat([(x, y, z) for x, y in rechteck(*R)], m, n=(0, 0, 1))
    if de:
        b.flat([(x0, y0, z + h), (x1, y0, z + h), (x1, y1, z + h), (x0, y1, z + h)], de, n=(0, 0, -1))
    if de:                                                       # Raumsonde: x0, y0, z0, x1, y1, z1, Helligkeit
        H.extra.setdefault("raeume", []).append([round(float(v), 2) for v in (x0, y0, z + .02, x1, y1, z + h - .02, min(.55, .16 + .22 * e * bool(licht)))])
    for l in licht:
        ledfeld(H, l[0], l[1], z + h, *(l[2:4] if len(l) > 3 else (e, r)))
    if not sockel:
        return
    s = H.z("sockel")
    for seite, a, c in (("s", x0, x1), ("n", x0, x1), ("w", y0, y1), ("o", y0, y1)):
        cut = sorted((q[1], q[2]) for q in tueren if q[0] == seite)
        k = a
        for u, v in cut + [(c, c)]:
            if u - k > .05:
                m, L = (k + u) / 2, u - k
                if seite in "sn":
                    s.rbox((m, y0 + .008 if seite == "s" else y1 - .008, z + .045), (L, .016, .09), sockel, .003, 1)
                else:
                    s.rbox((x0 + .008 if seite == "w" else x1 - .008, m, z + .045), (.016, L, .09), sockel, .003, 1)
            k = max(k, v)


def ledfeld(H, x, y, decke, e=1.0, r=7.0, rz=0.0, w=.60):
    """Bündiges LED-Feld im Deckenraster, dazu Licht."""
    def netz():
        q = Netz()
        extrude(q, rechteck(-w / 2, -w / 2, w / 2, w / 2), 0, .012, "lack_weiss_matt", None, .003, holes=[rechteck(-w / 2 + .022, -w / 2 + .022, w / 2 - .022, w / 2 - .022)])
        q.flat([(a, -.006, c) for a, c in rechteck(-w / 2 + .02, -w / 2 + .02, w / 2 - .02, w / 2 - .02)], "led_feld", n=(0, -1, 0))
        return q
    H.viel("led_feld", netz, at(x, y, decke, rz, HALF))
    H.lampe(x, y, decke - .12, e, r)


# ---- Büro ---------------------------------------------------------------------------------------------------------------
def schreibtisch(H, T, w=1.6, d=.8, koll=True, platte="platte_hell"):
    def netz():
        q = Netz()
        q.rbox((0, 0, .728), (w, d, .026), platte, .004, 1)
        q.rbox((0, 0, .7285), (w + .003, d + .003, .018), "kante_dunkel", .002, 1)
        q.rbox((0, .04, .69), (w - .30, .05, .05), "gestell_grau", .004, 1)
        for e in (-1, 1):
            q.rbox((e * (w / 2 - .16), 0, .015), (.07, d - .10, .03), "gestell_grau", .008, 1)
            q.rbox((e * (w / 2 - .16), .04, .36), (.065, .085, .68), "gestell_grau", .006, 1)
            q.rbox((e * (w / 2 - .16), 0, .70), (.05, d - .16, .03), "gestell_grau", .004, 1)
        q.rbox((0, d / 2 - .02, .55), (w - .36, .018, .30), "gestell_grau", .004, 1)
        q.rbox((0, d / 2 - .08, .645), (w - .5, .10, .015), "gestell_grau", .003, 1)
        q.revolve([(.0005, 0), (.035, 0), (.035, .004), (.0005, .005)], "flug_dunkel", 18, "z", (w * .30, d / 2 - .09, .741))
        return q
    H.viel(f"tisch_{round(w * 100)}_{round(d * 100)}", netz, T)
    if koll:
        wand_T(H, T, -w / 2, -d / 2 + .1, .62, w / 2, d / 2, .75)
        wand_T(H, T, -w / 2 + .05, d / 2 - .1, 0, w / 2 - .05, d / 2, .7)


def drehstuhl(H, T, stoff="stuhl_schwarz", arme=True, setzen=True):
    """Bürostuhl mit Fünffuß, Netzrücken und Armlehnen. Blick nach -y."""
    def netz():
        q = Netz()
        for i in range(5):
            a = TAU * i / 5 + .3
            c, s = math.cos(a), math.sin(a)
            q.tube([(.03 * c, .03 * s, .115), (.16 * c, .16 * s, .10), (.30 * c, .30 * s, .072)], [.024, .020, .014], "gestell_schwarz", 8)
            for f in (-1, 1):
                q.revolve([(.0005, -.011), (.026, -.010), (.029, 0), (.026, .010), (.0005, .011)], "gummi", 14, "x" if abs(s) > .6 else "y", (.30 * c - f * .017 * (1 if abs(s) > .6 else 0), .30 * s - f * .017 * (0 if abs(s) > .6 else 1), .029))
        zylinder(q, (0, 0, .10), (0, 0, .24), .028, "gestell_schwarz", 16)
        zylinder(q, (0, 0, .24), (0, 0, .42), .016, "stahl_gebuerstet", 14)
        q.rbox((0, .02, .425), (.20, .24, .05), "gestell_schwarz", .015, 2)
        S = [(-.24, .455), (-.20, .445), (.20, .445), (.235, .46), (.235, .50), (.18, .515), (-.12, .505), (-.21, .50), (-.245, .485)]
        cloth(q, S, .50, stoff, .03, 0, .01)
        q.tube([(0, .12, .43), (0, .27, .44), (0, .315, .52), (0, .30, .72)], .017, "gestell_schwarz", 10)
        L = lambda t: (.235 + .055 * math.sin(t * 2.6) + .05 * t, .56 + .56 * t)
        R = [(1 - abs(2 * k / 12 - 1) ** 3.2) for k in range(13)]
        G = np.array([[((k / 12 - .5) * (.47 - .10 * abs(t - .45)), L(t)[0] - .055 * (1 - R[k]) * 1.0, L(t)[1]) for k in range(13)] for t in np.linspace(0, 1, 11)])
        for f, dy in ((False, 0), (True, .012)):
            g = G + np.array([0, dy, 0])
            t = Netz().grid(g, "x")
            vorn = np.concatenate(t.N)[60][1] < 0
            q.grid(g, "stuhl_netz", flip=bool(vorn == f))
        kante = [tuple(p + np.array([0, .006, 0])) for p in list(G[0]) + list(G[1:, -1]) + list(G[-1][::-1][1:]) + list(G[::-1][1:, 0])]
        q.tube(kante, .012, "gestell_schwarz", 8, False)
        if arme:
            for e in (-1, 1):
                q.tube([(e * .12, .04, .425), (e * .27, .04, .44), (e * .285, .05, .50), (e * .285, .05, .665)], .013, "gestell_schwarz", 8)
                q.rbox((e * .285, .01, .68), (.075, .25, .028), "gummi", .012, 2)
        return q
    H.viel("drehstuhl_" + stoff + ("" if arme else "_ohne"), netz, T)
    if setzen:
        sitz(H, T, 0, 0, .50)
    wand_T(H, T, -.22, -.18, 0, .22, .22, .5) if abs(abs(math.degrees(math.atan2(np.asarray(T)[1, 0], np.asarray(T)[0, 0]))) % 90) < .5 else None


def bildschirm(H, T, bild="mon_akte", w=.55, h=.32, fuss=True):
    """Flachbildschirm, Unterkante der Tischplatte bei T."""
    def netz():
        q = Netz()
        z = .13 + h / 2 if fuss else 0
        q.rbox((0, 0, z), (w + .016, .022, h + .022), "geraet_schwarz", .005, 2)
        q.rbox((0, .022, z - .01), (w * .55, .03, h * .55), "geraet_schwarz", .012, 2)
        quad(q, -w / 2, z - h / 2 + .004, w / 2, z + h / 2, -.0118, bild)
        if fuss:
            q.rbox((0, .045, .10), (.05, .014, .20), "geraet_schwarz", .004, 1)
            q.rbox((0, .035, .005), (.24, .19, .010), "geraet_schwarz", .004, 1)
        return q
    H.viel(f"schirm_{bild}_{round(w * 100)}_{int(fuss)}", netz, T)


def tastatur(H, T):
    def netz():
        q = Netz().rbox((0, 0, .009), (.44, .13, .014), "geraet_schwarz", .004, 1)
        for r in range(5):
            for k in range(15):
                if r == 4 and 3 < k < 9:
                    continue
                q.rbox((-.195 + k * .0235 + (.004 * r if k else 0), .045 - r * .0215, .0185), (.0195, .0175, .006), "taste_grau", .0015, 1)
        q.rbox((-.195 + 6 * .0235 + .016, .045 - 4 * .0215, .0185), (.112, .0175, .006), "taste_grau", .0015, 1)
        for r in range(4):
            for k in range(3):
                q.rbox((.168 + k * .021, .045 - r * .0215, .0185), (.0175, .0175, .006), "taste_grau", .0015, 1)
        R = [[(.31 + a * math.cos(TAU * i / 20), -.005 + a * 1.75 * math.sin(TAU * i / 20), z) for i in range(20)] for a, z in ((.030, 0), (.032, .008), (.030, .022), (.020, .032), (.006, .035))]
        q.loft(R, "geraet_schwarz")
        q.rbox((.31, .034, .031), (.004, .016, .008), "gummi", .002, 1)
        return q
    H.viel("tastatur", netz, T)


def telefon(H, T):
    def netz():
        q = Netz()
        wange(q, [(-.09, 0), (.09, 0), (.09, .055), (-.09, .018)], -.10, .10, "geraet_schwarz", .006)
        n = math.atan2(.037, .18)
        M = at(0, 0, .037, 0, n)
        for r in range(4):
            for k in range(3):
                q.add(Netz().rbox((.005 + k * .026, .005 - r * .022, .003), (.020, .015, .006), "taste_grau", .002, 1), M)
        q.add(Netz().rbox((.03, .052, .002), (.095, .045, .003), "schirm_sitz", .001, 1), M)
        q.add(Netz().rbox((-.062, 0, .018), (.046, .185, .02), "geraet_schwarz", .009, 2), M)
        for e in (-1, 1):
            q.add(Netz().rbox((-.062, e * .074, .012), (.050, .040, .026), "geraet_schwarz", .009, 2), M)
        q.tube([(-.062 + .01 * math.cos(i * 1.3), -.095 - .0045 * i * (1 if i < 14 else 0) - (.063 if i >= 14 else 0), .008 + .006 * math.sin(i * 1.3) + .004) for i in range(15)], .0022, "geraet_schwarz", 5)
        return q
    H.viel("telefon", netz, T)


def ordner(H, T, L, seed, h=.32):
    """Reihe Aktenordner auf einem Brett, Rücken nach -y."""
    r = random.Random(seed)
    x = -L / 2 + .035
    farben = ("ordner_blau", "ordner_grau", "ordner_schwarz", "ordner_blau", "ordner_grau", "ordner_rot", "ordner_gruen")
    f = r.choice(farben)
    while x < L / 2 - .04:
        if r.random() < .22:
            f = r.choice(farben)
        if r.random() < .10:
            x += r.uniform(.05, .22)
            continue
        def netz(f=f):
            q = Netz().rbox((0, .14, h / 2), (.074, .285, h), f, .003, 1)
            q.rbox((0, -.0035, h * .60), (.052, .002, .15), "papier", .0008, 1)
            q.rbox((0, -.005, h * .60 + .04), (.040, .001, .014), "schrift_dunkel", .0004, 1)
            q.rbox((0, -.005, h * .60 + .012), (.034, .001, .006), "schrift_dunkel", .0004, 1)
            q.revolve([(.0085, -.0055), (.013, -.0055), (.013, -.002), (.0085, -.002)], "stahl_gebuerstet", 16, "y", (0, 0, h * .24))
            q.revolve([(.0005, -.003), (.0085, -.003)], "flug_dunkel", 14, "y", (0, 0, h * .24))
            return q
        H.viel("ordner_" + f, netz, np.asarray(T) @ at(x, r.uniform(0, .012), 0, 0, 0, r.uniform(-.012, .012)))
        x += .078


def regal(H, T, w=1.0, h=2.05, d=.38, boeden=5, art="ordner", seed=1, tueren=False, mat="moebel_weiss"):
    """Büroschrank; tueren: untere zwei Fächer geschlossen."""
    T = np.asarray(T, float)
    def netz():
        q = Netz()
        for e in (-1, 1):
            q.rbox((e * (w / 2 - .01), d / 2, h / 2), (.02, d, h), mat, .002, 1)
        q.rbox((0, d - .006, h / 2), (w - .04, .008, h - .02), mat, .001, 1)
        q.rbox((0, d / 2, h - .012), (w, d, .025), mat, .002, 1)
        q.rbox((0, d / 2 + .02, .04), (w - .04, d - .04, .08), "gestell_schwarz", .002, 1)
        for i in range(boeden):
            q.rbox((0, d / 2, .09 + i * (h - .10) / boeden), (w - .04, d - .02, .022), mat, .002, 1)
        if tueren:
            t = 2 * (h - .10) / boeden
            for e in (-1, 1):
                q.rbox((e * w / 4, -.010, .09 + t / 2), (w / 2 - .005, .018, t - .006), "moebel_front", .002, 1)
                q.rbox((e * .045, -.026, .09 + t - .16), (.012, .014, .14), "stahl_gebuerstet", .004, 1)
        return q
    H.viel(f"regal_{round(w * 100)}_{round(h * 100)}_{boeden}_{int(tueren)}_{mat}_{round(d * 100)}", netz, T)
    wand_T(H, T, -w / 2, 0, 0, w / 2, d, h)
    for i in range(2 if tueren else 0, boeden):
        z = .104 + i * (h - .10) / boeden
        if art == "ordner":
            ordner(H, T @ at(0, .02, z), w - .06, seed * 7 + i, min(.32, (h - .1) / boeden - .05))


def papier(H, T, n=1, seed=0):
    def netz():
        q = Netz()
        r = random.Random(4)
        for i in range(5):
            M = at(r.uniform(-.006, .006), r.uniform(-.006, .006), .0012 + i * .0022, r.uniform(-.05, .05))
            q.add(Netz().rbox((0, 0, 0), (.21, .297, .002), "papier", .0004, 1), M)
        M = at(0, 0, .0114)
        for k in range(14):
            q.add(Netz().rbox((-.02 if k % 5 == 4 else 0, .115 - k * .0155, 0), (.12 if k % 5 == 4 else .16, .0035, .0006), "schrift_grau", .0002, 1), M)
        q.add(Netz().rbox((-.05, .132, 0), (.07, .008, .0006), "schrift_dunkel", .0002, 1), M)
        return q
    H.viel("papierstapel", netz, T)


def becher(H, T, mat="becher_blau"):
    def netz():
        q = Netz().revolve([(.0005, .004), (.036, .004), (.038, .010), (.040, .092), (.0415, .095), (.0385, .095), (.036, .014), (.0005, .012)][:6], mat, 24, "z")
        q.revolve([(.0005, .078), (.0372, .078)], "kaffee", 20, "z")
        q.grid(np.array([[((.0385 - .0015 * k) * math.cos(a), (.0385 - .0015 * k) * math.sin(a), .095 - .02 * k) for a in np.linspace(0, TAU, 25)[:-1]] for k in (0, 1)]), mat, cv=True, flip=False)
        q.tube([(.038, 0, .078), (.062, 0, .076), (.068, 0, .052), (.058, 0, .030), (.038, 0, .026)], .0055, mat, 8)
        return q
    H.viel("becher_" + mat, netz, T)


def arbeitsplatz(H, T, bilder=("mon_akte", "mon_karte"), seed=1, stoff="stuhl_schwarz", w=1.6, tel=True, winkel=0.12):
    """Schreibtisch mit Stuhl, Bildschirmen, Tastatur, Telefon und Papier. Der Stuhl steht bei -y."""
    T = np.asarray(T, float)
    r = random.Random(seed * 13 + 5)
    schreibtisch(H, T, w)
    n = len(bilder)
    for i, m in enumerate(bilder):
        x = (i - (n - 1) / 2) * .59
        bildschirm(H, T @ at(x, .19 - abs(x) * .16, .741, -(i - (n - 1) / 2) * .28), m)
    tastatur(H, T @ at(0, -.17, .741, r.uniform(-.04, .04)))
    if tel:
        telefon(H, T @ at(-w / 2 + .17, -.10, .741, r.uniform(.1, .35)))
    papier(H, T @ at(w / 2 - .20, -.12, .741, r.uniform(-.3, .3)))
    becher(H, T @ at(w / 2 - .14, .16, .741, r.uniform(0, 6)), r.choice(("becher_blau", "becher_weiss", "becher_rot")))
    drehstuhl(H, T @ at(r.uniform(-.08, .08), -.66, 0, math.pi + r.uniform(-.35, .35)), stoff)


def rollcontainer(H, T):
    def netz():
        q = Netz().rbox((0, 0, .30), (.42, .55, .50), "moebel_weiss", .004, 1)
        for i, (z, h) in enumerate(((.49, .10), (.38, .115), (.18, .27))):
            q.rbox((0, -.283, z), (.405, .018, h - .006), "moebel_front", .002, 1)
            q.rbox((0, -.298, z + h / 2 - .028), (.13, .014, .012), "stahl_gebuerstet", .004, 1)
        for e in (-.16, .16):
            for f in (-.21, .21):
                q.revolve([(.0005, -.012), (.024, -.011), (.024, .011), (.0005, .012)], "gummi", 12, "x", (e, f, .025))
        return q
    H.viel("rollcontainer", netz, T)
    wand_T(H, T, -.21, -.28, 0, .21, .28, .55)


def tafelbild(H, T, w, h, bild, rahmen="alu_hell", ablage=True):
    """Whiteboard, Pinnwand, Karte oder Plakat an der Wand; Mitte bei T."""
    def netz():
        q = Netz()
        extrude(q, rechteck(-w / 2 - .02, -h / 2 - .02, w / 2 + .02, h / 2 + .02), 0, .022, rahmen, None, .004, holes=[rechteck(-w / 2, -h / 2, w / 2, h / 2)])
        quad(q, -w / 2, -h / 2, w / 2, h / 2, -.012, bild)
        if ablage:
            q.rbox((0, -.05, -h / 2 - .02), (w * .5, .07, .012), rahmen, .004, 1)
            for i, m in enumerate(("taste_rot", "ordner_blau", "ordner_schwarz")):
                q.tube([(-.2 + i * .15, -.05, -h / 2 - .005), (-.08 + i * .15, -.052, -h / 2 - .005)], .008, m, 10)
        return q
    H.viel(f"tafel_{bild}_{round(w * 100)}", netz, T)


def wanduhr(H, x, y, z, rz, r=.17):
    q = zifferblatt(r)
    H.z("uhren").add(q, at(x, y, z, rz))
    H.uhren = getattr(H, "uhren", 0) + 1
    zeiger(H, f"w{H.uhren}", at(x, y, z, rz), r)


def feuerloescher_wand(H, T):
    def netz():
        q = Netz().revolve([(.0005, 0), (.070, 0), (.078, .015), (.078, .40), (.066, .455), (.030, .485), (.024, .50), (.0005, .50)], "feuerrot", 28, "z", (0, -.10, 0))
        q.rbox((0, -.10, .52), (.05, .06, .05), "stahl_gebuerstet", .01, 2)
        q.rbox((0, -.13, .555), (.026, .13, .012), "gestell_schwarz", .004, 1)
        q.rbox((0, -.125, .585), (.026, .11, .012), "gestell_schwarz", .004, 1)
        q.tube([(.03, -.10, .52), (.10, -.10, .50), (.115, -.11, .36), (.10, -.12, .20)], .010, "gummi", 10)
        q.tube([(.10, -.12, .20), (.098, -.12, .12)], [.013, .018], "gummi", 10)
        q.rbox((0, -.1795, .24), (.09, .002, .16), "papier", .0008, 1)
        q.rbox((0, -.02, .30), (.06, .03, .20), "gestell_schwarz", .004, 1)
        return q
    H.viel("loescher", netz, T)
    H.viel("loescher_schild", lambda: Netz().rbox((0, -.004, 0), (.20, .006, .20), "schild_rot", .002, 1).rbox((-.02, -.008, -.01), (.045, .002, .10), "schrift_weiss", .0008, 1).rbox((.0, -.008, .055), (.07, .002, .02), "schrift_weiss", .0008, 1), np.asarray(T) @ at(0, 0, .95))


def fluchtschild(H, T, pfeil=0):
    """Leuchtendes Rettungszeichen über einer Tür."""
    q = Netz().rbox((0, -.03, 0), (.36, .05, .19), "lack_weiss_matt", .008, 2)
    q.rbox((0, -.056, 0), (.34, .003, .17), "rettung_gruen", .001, 1)
    M = at(0, -.0585, 0)
    q.add(Netz().rbox((.10, 0, 0), (.055, .001, .11), "schrift_licht", .0004, 1), M)
    fig = [((-.10, .045), (-.10, .045)), ((-.095, .02), (-.105, -.015)), ((-.105, -.015), (-.075, -.035)), ((-.075, -.035), (-.085, -.06)), ((-.105, -.015), (-.14, -.03)), ((-.14, -.03), (-.165, -.025)), ((-.095, .018), (-.065, .0)), ((-.095, .018), (-.13, .01))]
    q.add(Netz().flat([(x, 0, z) for x, z in kreis(-.088, .047, .013, 14)], "schrift_licht", n=(0, -1, 0)), M)
    for a, c in fig[1:]:
        q.add(Netz().flat([(x, 0, z) for x, z in strich(*a, *c, .015)], "schrift_licht", n=(0, -1, 0)), M)
    q.add(Netz().flat([(-.03, 0, .010), (.02, 0, .010), (.02, 0, .028), (.055, 0, 0), (.02, 0, -.028), (.02, 0, -.010), (-.03, 0, -.010)], "schrift_licht", n=(0, -1, 0)), M)
    H.z("schilder").add(q, T)


def kaffeekueche(H, T, w=2.4, oben=True, front="moebel_front"):
    """Küchenzeile mit Spüle, Kühlschrank links, Kaffeemaschine und Mikrowelle. Rückwand bei y = 0, Bedienung bei -y."""
    T = np.asarray(T, float)
    q = Netz()
    n = max(2, round(w / .6))
    q.rbox((0, -.30, .47), (w, .56, .74), "moebel_weiss", .003, 1)
    q.rbox((0, -.27, .05), (w - .02, .50, .10), "gestell_schwarz", .003, 1)
    q.rbox((0, -.31, .865), (w + .02, .63, .038), "arbeitsplatte", .004, 1)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        q.rbox((x, -.59, .47), (w / n - .006, .019, .735), front, .002, 1)
        q.rbox((x, -.606, .79), (.16, .014, .012), "stahl_gebuerstet", .004, 1)
        if oben:
            q.rbox((x, -.17, 1.80), (w / n - .004, .33, .68), "moebel_weiss", .003, 1)
            q.rbox((x, -.345, 1.80), (w / n - .006, .019, .68), front, .002, 1)
    q.rbox((0, -.005, 1.17), (w, .01, .58), "fliesen", .002, 1)
    sx = w / 2 - .45
    RR = lambda a, c, z: [(sx + x, -.32 + y, z) for x, y in rrect(-a, -c, a, c, .05, 4)]
    q.loft([RR(.25, .20, .886), RR(.235, .185, .888), RR(.215, .165, .884)], "stahl_gebuerstet", False, False)
    q.loft([RR(.215, .165, .884), RR(.205, .155, .8855)], "stahl_gebuerstet", False, True)
    q.tube([(sx, -.09, .88), (sx, -.09, 1.12), (sx, -.13, 1.18), (sx, -.22, 1.18), (sx, -.25, 1.13)], .012, "stahl_gebuerstet", 12)
    q.rbox((-w / 2 + .35, -.26, 1.03), (.48, .34, .28), "geraet_schwarz", .012, 2)
    q.rbox((-w / 2 + .30, -.434, 1.03), (.33, .008, .22), "schirm", .004, 1)
    q.rbox((-w / 2 + .53, -.434, 1.08), (.08, .008, .04), "leucht_gruen_klein", .002, 1)
    M = at(-w / 2 + .92, -.28, .885)
    q.add(Netz().rbox((0, .02, .18), (.24, .36, .36), "geraet_schwarz", .02, 2).rbox((0, -.17, .03), (.20, .16, .03), "stahl_gebuerstet", .006, 1).rbox((0, -.175, .27), (.16, .05, .06), "stahl_gebuerstet", .01, 2).rbox((0, -.163, .335), (.10, .004, .03), "schirm_sitz", .001, 1), M)
    H.z("kueche").add(q, T)
    for i in range(3):
        becher(H, T @ at(-w / 2 + 1.16 + i * .10, -.30 + .03 * (i % 2), .885, i), ("becher_weiss", "becher_blau", "becher_rot")[i])
    wand_T(H, T, -w / 2, -.60, 0, w / 2, 0, .89)
    if oben:
        wand_T(H, T, -w / 2, -.35, 1.46, w / 2, 0, 2.14)


def kuehlschrank(H, T):
    def netz():
        q = Netz().rbox((0, -.32, .95), (.60, .60, 1.88), "geraet_weiss", .010, 2)
        for z, h in ((1.35, 1.05), (.42, .78)):
            q.rbox((0, -.635, z), (.595, .04, h), "geraet_weiss", .012, 2)
            q.rbox((.24, -.672, z - (.28 if z > 1 else -.20)), (.018, .03, .32), "stahl_gebuerstet", .006, 2)
        return q
    H.viel("kuehlschrank", netz, T)
    wand_T(H, T, -.30, -.65, 0, .30, 0, 1.9)


def spind(H, T, n=3, seed=1, mat="spind_blau", h=1.85, tiefe=.50):
    """Stahlspinde mit Lüftungsschlitzen; T: Mitte hinten an der Wand."""
    def netz():
        q = Netz().rbox((0, -tiefe / 2, h / 2 + .10), (.40, tiefe, h), "spind_korpus", .003, 1)
        q.rbox((0, -tiefe - .008, h / 2 + .10), (.385, .018, h - .03), mat, .004, 1)
        for z0 in (.28, h - .22):
            for k in range(5):
                q.rbox((0, -tiefe - .0175, z0 + k * .022), (.20, .004, .007), "gestell_schwarz", .001, 1)
        q.rbox((.15, -tiefe - .022, 1.08), (.028, .012, .12), "stahl_gebuerstet", .004, 1)
        q.rbox((0, -tiefe - .0185, h - .34), (.09, .003, .035), "papier", .001, 1)
        for e in (-.17, .17):
            for f in (.05, tiefe - .05):
                q.rbox((e, -f, .05), (.03, .03, .10), "gestell_schwarz", .003, 1)
        return q
    T = np.asarray(T, float)
    for i in range(n):
        H.viel(f"spind_{mat}", netz, T @ at((i - (n - 1) / 2) * .40, 0, 0))
    wand_T(H, T, -n * .2, -tiefe, 0, n * .2, 0, h + .1)


def umkleidebank(H, T, w=1.6):
    def netz():
        q = Netz()
        for k in range(4):
            q.rbox((0, -.135 + k * .09, .45), (w, .075, .028), "bank_holz", .006, 2)
        for e in (-1, 1):
            q.tube([(e * (w / 2 - .15), -.15, 0), (e * (w / 2 - .15), -.15, .425), (e * (w / 2 - .15), .15, .425), (e * (w / 2 - .15), .15, 0)], .016, "gestell_schwarz", 10)
        return q
    H.viel(f"umkleidebank_{round(w * 100)}", netz, T)
    wand_T(H, T, -w / 2, -.18, 0, w / 2, .18, .46)
    for e in (-.45, .45):
        sitz(H, T, e, 0, .465)


def wartebank(H, T, n=4, stoff="sitz_blau"):
    """Sitzreihe aus geformten Schalen auf einem Stahlträger."""
    def netz():
        q = Netz()
        q.rbox((0, .02, .36), (n * .56, .06, .05), "stahl_gebuerstet", .006, 1)
        for e in (-1, 1):
            x = e * (n * .28 - .30)
            q.rbox((x, .02, .18), (.05, .05, .34), "stahl_gebuerstet", .006, 1)
            q.rbox((x, .0, .012), (.05, .56, .024), "stahl_gebuerstet", .010, 2)
        prof = [(-.24, .425), (-.21, .440), (-.12, .435), (0, .420), (.10, .418), (.17, .440), (.205, .50), (.235, .62), (.262, .74), (.280, .83)]
        for i in range(n):
            x = (i - (n - 1) / 2) * .56
            G = np.array([[(x + (k / 10 - .5) * .49, y + .0 - .020 * (2 * k / 10 - 1) ** 4 * (1 if z > .5 else 0), z + .022 * (2 * k / 10 - 1) ** 4 * (1 if z <= .5 else 0)) for k in range(11)] for y, z in prof])
            for f, d in ((0, 0), (1, 1)):
                g = G + (np.array([0, .012, -.016]) if d else 0)
                t = np.concatenate(Netz().grid(g, "x").N)[33]
                hoch = t[2] - t[1] > 0
                q.grid(g, stoff, flip=bool(hoch == bool(f)))
            q.tube([tuple(p + np.array([0, .006, -.008])) for p in list(G[0]) + list(G[1:, -1]) + list(G[-1][::-1][1:]) + list(G[::-1][1:, 0])], .009, stoff, 6, False)
            q.rbox((x, .02, .40), (.20, .16, .03), "gestell_schwarz", .006, 1)
        return q
    H.viel(f"wartebank_{n}_{stoff}", netz, T)
    wand_T(H, T, -n * .28, -.24, 0, n * .28, .28, .45)
    wand_T(H, T, -n * .28, .17, .45, n * .28, .28, .85)
    for i in range(n):
        sitz(H, T, (i - (n - 1) / 2) * .56, -.04, .44)


# ---- Außen ----------------------------------------------------------------------------------------------------------------
def flaeche(H, x0, y0, x1, y1, z, mat, zone="bau_boden"):
    H.z(zone).flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, n=(0, 0, 1))


def bordstein(H, p0, p1, z=0.0, h=.12, w=.14):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    rz = math.atan2(*(p1 - p0)[::-1])
    H.z("bau_bord").add(Netz().rbox((L / 2, 0, z + h / 2 - .10), (L, w, h + .20), "kantstein_hell", .015, 2), at(*p0, 0, rz))


def rand(H, a, b, absenkung=(), t=.15):
    """Bordstein um das ganze Grundstück (Halbmaße a, b) zur 15 cm tieferen Straße. absenkung: Einfahrten an der Front [(x0, x1)]."""
    q = H.z("bau_bord")
    for x0, y0, x1, y1 in ((-a, b - .16, a, b), (-a, -b, -a + .16, b), (a - .16, -b, a, b)):
        q.rbox(((x0 + x1) / 2, (y0 + y1) / 2, -.17), (x1 - x0, y1 - y0, .35), "kantstein_hell", .012, 1)
    k = -a
    for u, v in list(absenkung) + [(a, a)]:
        if u - k > .1:
            q.rbox(((k + u) / 2, -b + .08, -.17), (u - k, .16, .35), "kantstein_hell", .012, 1)
        if v > u:
            q.flat([(u, -b - .55, -t + .004), (v, -b - .55, -t + .004), (v, -b, .001), (u, -b, .001)], "kantstein_hell", n=(0, 0, 1))
            for x in (u, v):
                q.flat([(x, -b - .55, -t), (x, -b, -t), (x, -b, .001)], "kantstein_hell", n=(-1 if x == u else 1, 0, 0))
            merke(H, "rampen", p=((u + v) / 2, -b - .55, -t), q=((u + v) / 2, -b, 0), b=v - u)
        k = v


def streifen(H, x0, y0, x1, y1, z=.012, mat="farbe_weiss"):
    flaeche(H, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z, mat, "bau_mark")


def stellplaetze(H, x0, y0, n, w=2.6, l=5.2, rz=0.0, z=.012, zeichen=None):
    """n Stellplätze entlang x, Einfahrt bei -y (vor Drehung um x0, y0)."""
    M = at(x0, y0, 0, rz)
    b = H.z("bau_mark")
    for i in range(n + 1):
        b.add(Netz().flat([(i * w - .06, 0, z), (i * w + .06, 0, z), (i * w + .06, l, z), (i * w - .06, l, z)], "farbe_weiss", n=(0, 0, 1)), M)
    if zeichen:
        for i in range(n):
            text(b, zeichen, FETT, .46, "farbe_weiss", M @ at((i + .5) * w, 1.0, z, 0, -HALF), 0)


def pfostenzaun(H, p0, p1, z=0.0, h=2.0, mat="zaun_anthrazit"):
    """Doppelstabmattenzaun."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    n = max(1, round(L / 2.5))
    def netz():
        q = Netz()
        q.rbox((0, 0, h / 2), (.06, .04, h), mat, .004, 1)
        q.rbox((0, 0, h + .01), (.07, .05, .02), "gestell_schwarz", .004, 1)
        q.raw([(.03, 0, .06), (2.47, 0, .06), (2.47, 0, h - .02), (.03, 0, h - .02)], [(0, -1, 0)] * 4, [(.03, .06), (2.47, .06), (2.47, h - .02), (.03, h - .02)], [(0, 1, 2), (0, 2, 3)], "stabmatte")
        for z in (.08, h - .03):
            q.rbox((1.25, 0, z), (2.44, .014, .012), mat, .002, 1)
        return q
    T = at(*p0, z, math.atan2(*(p1 - p0)[::-1]))
    for i in range(n):
        H.viel(f"bau_zaun_{round(h * 10)}", netz, T @ at(i * L / n, 0, 0) @ np.diag([L / n / 2.5, 1, 1, 1]))
    H.z("zaunpfosten").add(Netz().rbox((L, 0, h / 2), (.06, .04, h), mat, .004, 1), T)
    wand_T(H, T, 0, -.04, 0, L, .04, h)


def mastleuchte(H, x, y, rz=0, h=6.0, arme=1, e=0):
    def netz():
        q = Netz().revolve([(.0005, 0), (.16, 0), (.16, .02), None, (.16, .02), (.075, .02), (.075, .9), (.055, .95), (.042, h), (.0005, h)], "alu_anthrazit", 20, "z")
        for a in range(arme):
            M = at(0, 0, 0, math.pi * a)
            q.add(Netz().rbox((0, -.35, h + .0), (.05, .8, .05), "alu_anthrazit", .008, 1).rbox((0, -.85, h), (.26, .62, .07), "alu_anthrazit", .02, 2).flat([(a_, b_, h - .0365) for a_, b_ in rechteck(-.10, -1.10, .10, -.62)], "leuchte_aussen", n=(0, 0, -1)), M)
        return q
    H.viel(f"bau_mast_{round(h)}_{arme}", netz, at(x, y, 0, rz))
    H.wand(x - .08, y - .08, 0, x + .08, y + .08, h)
    for a in range(arme):
        p = at(x, y, 0, rz + math.pi * a) @ np.array([0, -.85, h - .1, 1])
        H.lampe(*p[:3], 3.0, 14.0, art="aussen")


def polleraussen(H, x, y):
    H.viel("poller_edelstahl", lambda: Netz().revolve([(.0005, 0), (.09, 0), (.09, .008), None, (.057, .008), (.057, .80), (.057, .80), (.050, .815), (.0005, .82)], "stahl_gebuerstet", 24, "z").revolve([(.058, .66), (.058, .74)], "folie_rot", 24, "z"), at(x, y, 0))
    H.wand(x - .06, y - .06, 0, x + .06, y + .06, .85)


def klimageraet(H, T, w=2.4, d=1.3, h=1.3, zone="bau_dachtechnik"):
    """Lüftungsgerät für das Flachdach mit Lamellen und zwei Ventilatoren."""
    q = Netz().rbox((0, 0, h / 2 + .22), (w, d, h), "geraet_grau", .02, 2)
    for e in (-1, 1):
        q.rbox((e * w * .32, 0, .10), (.16, d + .1, .22), "gestell_grau", .01, 1)
        for k in range(12):
            q.rbox((e * w * .24, -d / 2 - .008, .42 + k * (h - .4) / 12), (w * .40, .03, .018), "gestell_grau", .003, 1)
        q.revolve([(.30, h + .22), (.42, h + .22), (.42, h + .40), (.38, h + .40), (.36, h + .28), (.30, h + .24)], "geraet_grau", 32, "z", (e * w * .24, 0, 0))
        q.revolve([(.0005, h + .33), (.09, h + .33), (.09, h + .25)][::-1], "gestell_schwarz", 20, "z", (e * w * .24, 0, 0))
        for k in range(6):
            a = TAU * k / 6
            q.rbox((e * w * .24 + .22 * math.cos(a), .22 * math.sin(a), h + .30), (.24, .13, .008), "gestell_schwarz", .002, 1, None) if k % 3 == 0 else q.add(Netz().rbox((.22, 0, 0), (.26, .12, .008), "gestell_schwarz", .002, 1), at(e * w * .24, 0, h + .30, a, .3))
        for k in range(5):
            q.tube([(e * w * .24 + (.09 + k * .075) * math.cos(t), (.09 + k * .075) * math.sin(t), h + .405) for t in np.linspace(0, TAU, 25)], .004, "gestell_grau", 4, False)
    H.z(zone).add(q, T)


def lamellendecke(b, x0, y0, x1, y1, z, teilung=.12, art="eiche"):
    """Untersicht eines Vordachs: schwarzer Grund, davor Holzleisten mit Schattenfuge. z = Unterkante des Dachs."""
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, z - .004), (x1 - x0, y1 - y0, .008), "gestell_schwarz", .002, 1)
    n = round((x1 - x0) / teilung)
    for i in range(n):
        b.rbox((x0 + (i + .5) * (x1 - x0) / n, (y0 + y1) / 2, z - .026), (teilung * .72, y1 - y0, .036), art, .005, 1)


def attika(H, x0, y0, x1, y1, z, h=.9, t=.30, ma="fassade_hell", dach="dach_kies"):
    """Flachdach mit Brüstung und Blechabdeckung."""
    b = H.z("bau_dach")
    b.flat([(x0 + t, y0 + t, z + .08), (x1 - t, y0 + t, z + .08), (x1 - t, y1 - t, z + .08), (x0 + t, y1 - t, z + .08)], dach, n=(0, 0, 1))
    for p0, p1 in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        mauer(H, "bau_dach", p0, p1, z, z + h, t, ma, "attika_innen", koll=False)
        L = math.dist(p0, p1)
        b.add(Netz().rbox((L / 2, t / 2 - .01, z + h + .015), (L + .08, t + .10, .04), "alu_anthrazit", .008, 1), at(*p0, 0, math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
    H.wand(x0, y0, z - .3, x1, y1, z + .08)


def leuchtbuchstaben(H, txt, T, size, mat, tief=.12, font=FETT, space=.0, align="c", zone="bau_schrift"):
    """Kastenbuchstaben mit leuchtender Front."""
    b = H.z(zone)
    text(b, txt, font, size, "alu_anthrazit", np.asarray(T, float), tief, align, space)
    text(b, txt, font, size, mat, np.asarray(T, float) @ at(0, -tief - .004, 0), 0, align, space)


def fahrzeug(H, art, x, y, deg, z=0.0, **o):
    """Einsatzfahrzeug aus blaufahrzeuge.py; Front zeigt nach -y bei 0 Grad."""
    H.extra.setdefault("fahrzeuge", []).append([art, round(x, 2), round(y, 2), round(z, 3), round(deg, 1), o])


def pflanze(H, art, x, y, z=0.0, s=1.0, deg=None):
    """Baum, Strauch oder Hecke aus assets/pflanzen (stellt src/wache.gd auf)."""
    H.extra.setdefault("pflanzen", []).append([art, round(x, 2), round(y, 2), round(z, 2), round((x * 57 + y * 31) % 360 if deg is None else deg, 1), s])


def beet_modern(H, x0, y0, x1, y1, h=.42, art="lorbeer", s=.8, schritt=1.1, seed=1):
    """Pflanzbeet mit Sichtbetonrand."""
    b = H.z("bau_beete")
    for a in ((x0, y0, x1, y0 + .16), (x0, y1 - .16, x1, y1), (x0, y0 + .16, x0 + .16, y1 - .16), (x1 - .16, y0 + .16, x1, y1 - .16)):
        b.rbox(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, h / 2 - .1), (a[2] - a[0], a[3] - a[1], h + .2), "sichtbeton_hell", .012, 2)
    b.flat([(x0 + .1, y0 + .1, h - .07), (x1 - .1, y0 + .1, h - .07), (x1 - .1, y1 - .1, h - .07), (x0 + .1, y1 - .1, h - .07)], "erde", n=(0, 0, 1))
    H.wand(x0, y0, 0, x1, y1, h)
    r = random.Random(seed)
    nx, ny = max(1, round((x1 - x0 - .4) / schritt)), max(1, round((y1 - y0 - .4) / schritt))
    for i in range(nx):
        for j in range(ny):
            pflanze(H, art if isinstance(art, str) else art[(i + j) % len(art)], x0 + .2 + (i + .5) * (x1 - x0 - .4) / nx + r.uniform(-.1, .1), y0 + .2 + (j + .5) * (y1 - y0 - .4) / ny + r.uniform(-.08, .08), h - .08, s * r.uniform(.85, 1.12), r.uniform(0, 360))
