"""Schreinerhaus, Brasserie, Apotheke (Obergeschosse): Architekturbüro, Musiker-Loft, Küchenchef, Billardclub, Arztpraxis,
Zahnarztpraxis, Wohnung mit Fitnessraum. Eigene Bauteile stehen oben, die Etagen unten."""
import kita as ki
from stockmoebel import *  # noqa: F401,F403
from mathutils import Vector

from stockwerke import T, Y1

Vector2 = lambda p: Vector((p[0], p[1]))

GRAD = math.radians


# ==== Werkzeug ================================================================================================
def T3(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    """Lage im Raum, Winkel in Grad (erst x, dann y, dann z)."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(GRAD(rz), 4, "Z") @ Matrix.Rotation(GRAD(ry), 4, "Y") @ Matrix.Rotation(GRAD(rx), 4, "X")


def an(b, f, *a, **k):
    """Baut f(q) in einen eigenen Netzbauer und setzt ihn mit T3(*a) ein."""
    q = MeshBuilder()
    f(q)
    b.add(q, T3(*a, **k))


def scheibe(b, r, d, m, x=0, y=0, z=0, rx=0, ry=0, rz=0, n=24, fase=.002):
    """Kreisscheibe der Dicke d mit gebrochenen Kanten, Achse z vor der Drehung."""
    an(b, lambda q: q.lathe([(r - fase, 0), (r, fase), (r, d - fase), (r - fase, d)], 0, 0, m, n), x, y, z, rx, ry, rz)


def reif(b, prof, m, x=0, y=0, z=0, rx=0, ry=0, rz=0, n=30):
    """Geschlossener Ring aus einem Profil [(Radius, z)], innen offen."""
    q = MeshBuilder()
    q.lathe(prof + prof[:1], 0, 0, m, n)
    for l in (q.f, q.m, q.s):
        del l[-2:]
    b.add(q, T3(x, y, z, rx, ry, rz))


def polster(b, x0, y0, z0, x1, y1, z1, r, m, bauch=.0, n=5):
    """Kissen mit runden Kanten und leicht gewölbter Ober- und Unterseite."""
    r = min(r, (z1 - z0) / 2 - .001, (x1 - x0) / 2 - .02, (y1 - y0) / 2 - .02)
    W, D = x1 - x0, y1 - y0
    lagen = []
    for i in range(n + 1):
        a = HALF * i / n
        lagen.append((r * (1 - math.sin(a)), z0 + r - r * math.cos(a)))
    lagen += [(q, z1 + z0 - z) for q, z in reversed(lagen)]
    if bauch:
        s = min(W, D)
        oben = [(r + s * k, z1 + bauch * f) for k, f in ((.06, .45), (.16, .85), (.28, 1.0))]
        lagen = lagen + oben
    ringe = []
    for q, z in lagen:
        ringe.append([(p[0], p[1], z) for p in ki.rrect(x0 + q, y0 + q, x1 - q, y1 - q, max(.004, r * 1.15 - q * .6), 4)])
    loft(b, ringe, m)


def linie(b, x0, y0, x1, y1, s=.0012, m="lack_schwarz", z=.0016):
    """Gezeichneter Strich auf einem Blatt in der xy-Ebene."""
    d = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / d * s / 2, (x1 - x0) / d * s / 2
    b.face([(x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z), (x0 + nx, y0 + ny, z)], m, False, True)


def flaeche(b, x0, y0, x1, y1, m="lack_schwarz", z=.0014):
    b.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, False, True)


def kreis(b, x, y, r, s=.0010, m="lack_schwarz", n=20, a0=0, a1=360):
    p = [(x + r * math.cos(GRAD(a0 + (a1 - a0) * i / n)), y + r * math.sin(GRAD(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    for a, c in zip(p, p[1:]):
        linie(b, *a, *c, s, m)


def schrift(b, x, y, w, hh, r, m="lack_grau", z=.0016):
    """Angedeutete Textzeile."""
    while w > .004:
        l = min(w, r.uniform(1.2, 4.5) * hh)
        flaeche(b, x, y, x + l, y + hh, m, z)
        x, w = x + l + hh * .8, w - l - hh * .8


# ==== Architekturbüro =========================================================================================
def zeichnung(b, art, w, hh, seed=0, papier="papier"):
    """Bauzeichnung auf Papier: grundriss, ansicht, schnitt, lageplan. Mitte im Ursprung, Blatt in der xy-Ebene, Vorderseite oben."""
    r = random.Random(seed)
    b.box(-w / 2, -hh / 2, 0, w / 2, hh / 2, .0008, papier)
    m = .02 * w
    X0, Y0, X1, Y1_ = -w / 2 + m, -hh / 2 + m, w / 2 - m, hh / 2 - m
    for q in ((X0, Y0, X1, Y0), (X1, Y0, X1, Y1_), (X1, Y1_, X0, Y1_), (X0, Y1_, X0, Y0)):
        linie(b, *q, .0010)
    kx = X1 - .20 * w                                         # Schriftfeld
    linie(b, kx, Y0, kx, Y0 + .16 * hh)
    linie(b, kx, Y0 + .16 * hh, X1, Y0 + .16 * hh)
    for i in range(4):
        schrift(b, kx + .01 * w, Y0 + (.018 + i * .034) * hh, r.uniform(.08, .16) * w, .012 * hh, r)
    L, B = (X1 - X0) * .74, (Y1_ - Y0) * .60
    ax, ay = X0 + (X1 - X0) * .06, Y0 + (Y1_ - Y0) * .24
    P = lambda u, v: (ax + u * L, ay + v * B)
    zug = lambda *p, s=.0014, mat="lack_schwarz": [linie(b, *P(*a), *P(*c), s, mat) for a, c in zip(p, p[1:])]
    if art == "grundriss":
        dick = .011 * w / 1.0
        waende = [((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, .56), (.62, .56)), ((.62, 0), (.62, .30)), ((.62, .44), (.62, 1)), ((.30, .56), (.30, 1)), ((.62, .42), (1, .42)), ((.80, .42), (.80, .78))]
        for a, c in waende:
            linie(b, *P(*a), *P(*c), dick if a[0] in (0, 1) and c[0] in (0, 1) else dick * .6)
        for u0, u1, v in ((.10, .25, 0), (.36, .52, 0), (.70, .90, 0), (.08, .22, 1), (.38, .55, 1), (.70, .84, 1)):
            flaeche(b, P(u0, v)[0], P(u0, v)[1] - dick * .55, P(u1, v)[0], P(u0, v)[1] + dick * .55, papier, .0018)
            for q in (-.3, .3):
                linie(b, P(u0, v)[0], P(u0, v)[1] + dick * q, P(u1, v)[0], P(u0, v)[1] + dick * q, .0009, z=.0020)
        for u, v, a in ((.40, .56, 0), (.12, .56, 90), (.62, .44, 180), (.70, .42, 0)):
            c = P(u, v)
            kreis(b, *c, .075 * L, .0008, n=8, a0=a, a1=a + 90)
            linie(b, *c, c[0] + .075 * L * math.cos(GRAD(a)), c[1] + .075 * L * math.sin(GRAD(a)), .0014)
        for i in range(11):
            zug((.82 + i * .015, .80), (.82 + i * .015, .97), s=.0008)
        for u0, v0, u1, v1 in ((.05, .62, .20, .86), (.07, .64, .18, .70), (.10, .10, .32, .26), (.42, .14, .56, .40), (.36, .86, .58, .97), (.68, .08, .92, .22)):
            zug((u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0), s=.0008, mat="lack_grau")
        for q in (.0, .30, .62, 1.0):
            zug((q, -.07), (q, -.13), s=.0007)
        zug((0, -.10), (1, -.10), s=.0007)
        for i in range(3):
            schrift(b, P(.10 + i * .33, 0)[0], P(0, -.085)[1], .05 * w, .010 * hh, r)
        for q in (0, .56, 1):
            zug((1.05, q), (1.09, q), s=.0007)
        zug((1.07, 0), (1.07, 1), s=.0007)
    elif art == "ansicht":
        zug((-.06, 0), (1.14, 0), s=.0045)
        zug((.10, 0), (.10, .82), (.90, .82), (.90, 0), s=.0024)
        for v in (.20, .24, .80):
            zug((.09, v), (.91, v), s=.0011)
        zug((.08, .82), (.20, 1.02), (.80, 1.02), (.92, .82), s=.0022)
        for i in range(6):
            u = .155 + i * .125
            for v, q in ((.30, .15), (.52, .14), (.69, .09)):
                zug((u, v), (u + .062, v), (u + .062, v + q), (u, v + q), (u, v), s=.0012)
                zug((u + .031, v), (u + .031, v + q), s=.0007)
                zug((u - .012, v + q + .014), (u + .074, v + q + .014), s=.0014)
        for i in range(3):
            u = .15 + i * .26
            zug((u, 0), (u, .16), (u + .18, .16), (u + .18, 0), s=.0014)
            flaeche(b, *P(u + .01, .02), *P(u + .17, .15), "k_taube", .0013)
        for i in range(4):
            u = .27 + i * .14
            zug((u, .86), (u, .96), (u + .05, .96), (u + .05, .86), (u, .86), s=.0011)
        for u, q in ((-.01, .30), (1.03, .40)):
            x, y = P(u, 0)
            linie(b, x, y, x, y + q * B * .6, .0018)
            for k in range(5):
                kreis(b, x + r.uniform(-.02, .02) * w, y + (q + .1 * r.random()) * B, r.uniform(.025, .045) * w, .0007, "k_salbei_dunkel", 12)
    elif art == "schnitt":
        zug((-.06, .10), (1.10, .10), s=.0040)
        for v in (.0, .10, .34, .56, .76):
            flaeche(b, *P(.08, v - .012), *P(.92, v + .012))
        for u in (.08, .52, .92):
            flaeche(b, *P(u - .010, 0), *P(u + .010, .80))
        zug((.06, .78), (.50, 1.06), (.94, .78), s=.0050)
        for k, v in enumerate((.10, .34, .56)):
            n = 9
            p = []
            for i in range(n):
                q = i / n if k % 2 == 0 else 1 - i / n
                p += [(.56 + q * .26, v + (i / n) * .22), (.56 + q * .26, v + ((i + 1) / n) * .22)]
            zug(*p, s=.0012)
        for u, v in ((.20, .122), (.34, .362), (.24, .582)):
            x, y = P(u, v)
            kreis(b, x, y + .150 * B, .010 * w, .0012, n=10)
            zug((u, v), (u, v + .12), s=.0045)
    else:
        for i in range(5):
            for j in range(4):
                u, v = i * .21, j * .27
                if (i, j) == (2, 2):
                    kreis(b, *P(u + .08, v + .10), .055 * w, .0012, "k_salbei_dunkel")
                    continue
                f = "lack_rot" if (i, j) == (3, 1) else ("lack_grau", "k_grau")[r.random() > .5]
                q, s_ = r.uniform(.12, .17), r.uniform(.15, .21)
                flaeche(b, *P(u, v), *P(u + q, v + .07), f)
                flaeche(b, *P(u, v), *P(u + .05, v + s_), f)
                flaeche(b, *P(u + q - .04, v), *P(u + q, v + s_), f, .0013)
        for j in range(26):
            u, v = r.uniform(-.02, 1.02), r.choice((.235, .505, .775)) + r.uniform(-.008, .008)
            kreis(b, *P(u, v), .008 * w, .0008, "k_salbei_dunkel", 8)


def blatt(o, art, w, hh, x=0, z=1.5, seed=0, y=0.0):
    """Zeichnung mit vier Nadeln an der Wand."""
    def f():
        b = MeshBuilder()
        an(b, lambda q: zeichnung(q, art, w, hh, seed), 0, -.002, 0, 90)
        for s in (-1, 1):
            for t in (-1, 1):
                scheibe(b, .005, .007, "lack_rot", s * (w / 2 - .012), -.002, t * (hh / 2 - .012), 90, n=10)
        return b
    o.fix(piece(f"zeichnung_{art}_{w}_{hh}_{seed}", f, 0), x, y, z, solid=False)


def zeichentisch(o, art="grundriss", seed=0):
    """Zeichentisch auf Säulengestell; E stellt die Platte steiler. Front -y, Mitte."""
    def gestell():
        b = MeshBuilder()
        for s in (-1, 1):
            b.prism(ki.rrect(-.36, 0, .36, .05, .02, 3), [], s * .48 - .03, s * .48 + .03, side(), "lack_anthrazit")
            for y in (-.33, .33):
                b.lathe([(.018, -.0), (.020, .006), (.012, .012)], s * .48, y, "gummi", 12)
            b.box(s * .48 - .022, -.04, .05, s * .48 + .022, .04, .74, "lack_anthrazit")
            b.box(s * .48 - .014, -.028, .74, s * .48 + .014, .028, .93, "edelstahl")
            scheibe(b, .045, .02, "edelstahl", s * .48 + (.022 if s > 0 else -.042), 0, .95, 0, 90)
            scheibe(b, .030, .03, "lack_schwarz", s * .48 + (.030 if s > 0 else -.060), 0, .72, 0, 90)
        b.box(-.46, -.012, .30, .46, .012, .36, "lack_anthrazit")
        b.tube([(-.48, 0, .95), (.48, 0, .95)], .014, "edelstahl", 12)
        b.box(-.42, -.20, .16, .42, .16, .175, "eiche")
        return b

    def platte():
        q = MeshBuilder()
        q.box(-.70, -.46, .020, .70, .46, .045, "kiefer")
        q.box(-.70, -.485, .020, .70, -.462, .060, "eiche")
        q.box(-.685, -.445, .045, .685, .445, .0462, "k_nebel")
        an(q, lambda p: zeichnung(p, art, 1.00, .70, seed), -.06, .04, .0464)
        for x in (-.48, .48):
            q.box(x - .02, -.40, -.015, x + .02, .40, .020, "lack_anthrazit")
        y = -.13                                              # Zeichenschiene mit Seilzug
        q.box(-.66, y - .024, .0485, .66, y + .024, .0535, "aquariumglas")
        q.box(-.66, y - .006, .0535, .66, y + .006, .062, "lack_schwarz")
        for s in (-1, 1):
            q.tube([(s * .672, -.44, .053), (s * .672, .44, .053)], .0012, "edelstahl", 4)
            q.box(s * .672 - .02, y - .03, .048, s * .672 + .02, y + .03, .062, "lack_schwarz")
            for yy in (-.44, .44):
                scheibe(q, .012, .008, "messing", s * .672, yy, .046, n=12)
        q.prism([(.08, y + .026), (.36, y + .026), (.08, y + .30)], [[(.12, y + .060), (.12, y + .205), (.265, y + .060)]], .0485, .0510, plan(), "k_senf")
        q.box(-.44, -.462, .060, -.29, -.452, .068, "lack_gelb")
        q.box(-.22, -.462, .060, -.07, -.452, .068, "lack_rot")
        q.box(.12, -.464, .060, .20, -.450, .074, "papier")
        b = MeshBuilder()
        b.add(q, T3(rx=26))
        return b
    o.fix(piece("zeichentisch_gestell", gestell, .002))
    o.move(piece(f"zeichenplatte_{art}_{seed}", platte, 0), 0, 0, .95, ("kipp", 34))


def fensterquad(b, x, y0, z0, w, hh, m="k_grau"):
    """Fenster an einer Modellfassade (Ebene y = y0, Blick -y)."""
    b.face([(x - w / 2, y0, z0), (x + w / 2, y0, z0), (x + w / 2, y0, z0 + hh), (x - w / 2, y0, z0 + hh)], m, False, True)


def modellhaus(b, x0, y0, x1, y1, hh, m="lack_weiss", dach="sattel", ge=.030, quer=False, fm="k_taube"):
    """Haus für das Stadtmodell mit Fenstern an allen Seiten."""
    b.box(x0, y0, 0, x1, y1, hh, m)
    cx, cy, W, D = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    n = max(1, round((hh - .006) / ge))
    for a, L, t in ((0, W, D), (180, W, D), (90, D, W), (270, D, W)):
        q = MeshBuilder()
        k = max(1, int(L / .024))
        for j in range(n):
            for i in range(k):
                x = (i - (k - 1) / 2) * L / k
                fensterquad(q, x, -t / 2 - .0006, .006 + j * ge, .011 if j else .016, ge * (.58 if j else .66), fm)
        q.box(-L / 2 - .002, -t / 2 - .002, hh - .003, L / 2 + .002, -t / 2 + .002, hh, m)
        q.box(-L / 2, -t / 2 - .0015, ge + .001, L / 2, -t / 2, ge + .003, m)
        b.add(q, T3(cx, cy, 0, rz=a))
    if dach == "sattel":
        if quer:
            b.prism([(y0 - .003, hh), (y1 + .003, hh), (cy, hh + D * .42)], [], x0, x1, side(), "k_ziegel_hell" if m == "kiefer" else m)
        else:
            b.prism([(x0 - .003, hh), (x1 + .003, hh), (cx, hh + W * .42)], [], -y1, -y0, front(), "k_ziegel_hell" if m == "kiefer" else m)
    elif dach == "mansarde":
        for z0, z1, r0, r1 in ((hh, hh + .030, 0, .010), (hh + .030, hh + .040, .010, .030)):
            loft(b, [[(p[0], p[1], z) for p in rect(x0 + r, y0 + r, x1 - r, y1 - r)] for z, r in ((z0, r0), (z1, r1))], m)
        b.s[-12:] = [False] * 12
    else:
        b.box(x0 + .004, y0 + .004, hh, x1 - .004, y1 - .004, hh + .001, "kork")
        for q in ((x0, y0, x1, y0 + .003), (x0, y1 - .003, x1, y1), (x0, y0, x0 + .003, y1), (x1 - .003, y0, x1, y1)):
            b.box(q[0], q[1], hh, q[2], q[3], hh + .006, m)
        b.box(cx - .012, cy - .010, hh, cx + .010, cy + .012, hh + .014, m)


def stadtmodell():
    """Städtebauliches Modell 1:200 auf Grundplatte 1,70 × 1,05 m: Straßenzüge, Platz mit Bäumen, Neubau in Holz und Glas."""
    b, r = MeshBuilder(), random.Random(5)
    b.box(-.85, -.525, 0, .85, .525, .030, "kiefer")
    b.box(-.84, -.515, .030, .84, .515, .033, "k_creme")
    g = MeshBuilder()
    # Gehwegplatten der Baublöcke
    bloecke = [(-.80, .13, -.32, .48), (-.80, -.46, -.32, -.01), (-.20, .20, .44, .48), (.56, .13, .80, .48), (.56, -.46, .80, -.01)]
    for q in bloecke:
        g.prism(ki.rrect(*q, .012, 3), [], 0, .004, plan(), "lack_weiss")
    g.prism(ki.rrect(-.20, -.46, .44, .08, .012, 3), [], 0, .004, plan(), "kork")
    b.add(g, T3(z=.033))
    H = MeshBuilder()
    for q in bloecke[:2]:                                     # Blockrand, zum Hof offen
        x = q[0] + .012
        while x < q[2] - .05:
            w = min(r.uniform(.075, .105), q[2] - .012 - x)
            for y0, y1 in ((q[1] + .012, q[1] + .092), (q[3] - .092, q[3] - .012)):
                modellhaus(H, x, y0, x + w - .001, y1, r.choice((.095, .110, .122)), dach=r.choice(("sattel", "mansarde", "sattel")), quer=True)
            x += w
        for x0 in (q[0] + .012, q[2] - .092):
            modellhaus(H, x0, q[1] + .094, x0 + .080, q[3] - .094, .100, dach="sattel")
    x = -.188
    for w in (.10, .12, .09, .11, .095, .10):
        modellhaus(H, x, .225, x + w - .001, .330, r.choice((.100, .118, .128)), dach=("mansarde", "sattel")[x > .1], quer=True)
        x += w
    modellhaus(H, -.16, .39, .40, .462, .034, dach="flach")
    for q in bloecke[3:]:
        modellhaus(H, q[0] + .014, q[1] + .014, q[2] - .014, q[1] + .10, .120, dach="flach")
        modellhaus(H, q[0] + .014, q[3] - .10, q[2] - .014, q[3] - .014, .090, dach="mansarde")
        modellhaus(H, q[2] - .09, q[1] + .102, q[2] - .014, q[3] - .102, .150, dach="flach")
    # Neubau: gestaffelte Decken auf Stützen, Glasfassade, Dachgarten
    for i, (x0, y0, x1, y1) in enumerate(((-.02, -.40, .38, -.19), (-.02, -.40, .38, -.19), (.02, -.40, .38, -.19), (.02, -.40, .34, -.21), (.10, -.40, .34, -.21), (.10, -.40, .30, -.23), (.16, -.40, .30, -.23))):
        z = i * .032
        H.box(x0, y0, z + .028, x1, y1, z + .032, "kiefer")
        H.box(x0 + .012, y0 + .012, z, x1 - .012, y1 - .012, z + .028, "aquariumglas")
        H.box((x0 + x1) / 2 - .03, y0 + .06, z, (x0 + x1) / 2 + .03, y1 - .06, z + .028, "eiche_dunkel")
        k = round((x1 - x0) / .04)
        for j in range(k + 1):
            for y in (y0 + .004, y1 - .004):
                x = x0 + .004 + j * (x1 - x0 - .008) / k
                H.box(x - .0012, y - .0012, z, x + .0012, y + .0012, z + .028, "eiche_dunkel")
    def baum(q, x, y, z, s, m):
        q.tube([(x, y, z), (x, y, z + s * 1.2)], .0016, "messing", 5)
        ki.ball(q, x, y, z + s * 1.55, s * .62, s * .62, s * .72, m, 10, .25, x * 7)
    for i in range(4):
        for j in range(3):
            baum(H, -.165 + i * .042, -.42 + j * .065, 0, .026, ("k_salbei", "k_salbei_dunkel")[(i + j) % 2])
    for i in range(12):
        baum(H, -.15 + i * .052, .055, 0, .020, "k_salbei")
    for q in bloecke[:2]:
        for i in range(7):
            baum(H, q[0] + .13 + r.uniform(0, .22), (q[1] + q[3]) / 2 + r.uniform(-.05, .05), 0, r.uniform(.016, .024), "k_salbei")
    for x, y, z in ((.05, -.37, .160), (.06, -.33, .160), (.05, -.25, .160), (.13, -.36, .224), (.13, -.27, .224)):
        baum(H, x, y, z, .012, "k_salbei_dunkel")
    for i in range(9):                                        # Bänke und Leute auf dem Platz
        x, y = r.uniform(-.17, -.03), r.uniform(-.21, .0)
        H.lathe([(.0022, 0), (.0030, .005), (.0018, .009), (.0020, .011), (.0004, .0125)], x, y, "k_grau", 6)
    H.lathe([(.034, 0), (.036, .006), (.032, .007), (.030, .004)], -.09, -.10, "k_taube", 24)
    b.add(H, T3(z=.037))
    for i in range(16):                                       # Autos und Straßenbahn
        m = ("lack_rot", "lack_blau", "lack_schwarz", "k_senf", "lack_weiss")[i % 5]
        if i < 9:
            x, y, a = -.76 + i * .165 + r.uniform(-.02, .02), (.045, .095)[i % 2] if i < 4 else .115, 0
        else:
            x, y, a = (-.275, -.245, .485, .515)[i % 4], r.uniform(-.44, .44), 90
        an(b, lambda q: (q.box(-.011, -.0045, .001, .011, .0045, .0050, m), q.box(-.005, -.0040, .0050, .006, .0040, .0080, "k_grau")), x, y, .033, rz=a)
    b.box(.60, -.505, .0332, .80, -.480, .036, "messing")
    return b


def baukoerper(k):
    """Kleines Arbeitsmodell aus Holz (greifbar)."""
    b = MeshBuilder()
    if k == 0:
        for i, (a, c) in enumerate(((.10, .06), (.085, .05), (.06, .045), (.06, .03))):
            b.box(-a, -c, i * .045, a, c, i * .045 + .044, "kiefer")
    elif k == 1:
        b.box(-.09, -.05, 0, .09, .05, .006, "kork")
        b.prism([(-.045, .006), (.045, .006), (.045, .07), (0, .115), (-.045, .07)], [], -.07, .07, side(), "lack_weiss")
        b.box(-.03, -.052, .03, .03, -.045, .06, "k_taube")
        b.box(.02, .005, .075, .036, .021, .125, "k_ziegel")
    elif k == 2:
        for i in range(7):
            an(b, lambda q: q.box(-.05, -.05, 0, .05, .05, .022, "eiche" if i % 2 else "kiefer"), 0, 0, i * .0225, rz=i * 9)
    else:
        b.box(-.10, -.07, 0, .10, .07, .006, "lack_weiss")
        for i in range(9):
            x = -.08 + i * .02
            b.prism([(-.055, .006), (.055, .006), (.055, .012 + .05 * math.sin(i * .4)), (0, .07 + .03 * math.sin(i * .7)), (-.055, .03)], [], x - .003, x + .003, side(), "kiefer")
    return b


def rechner(o, x=0, y=0, z=.75, rot=0.0, w=.60, maus=True):
    """Bildschirm mit Tastatur und Maus; E schaltet ein."""
    hh = w * 9 / 16
    q = o.neu(x, y, z, rot)

    def f():
        b = MeshBuilder()
        b.box(-w / 2 - .008, -.018, .13, w / 2 + .008, 0, .13 + hh + .016, "lack_schwarz")
        b.box(-w / 4, 0, .13 + hh * .3, w / 4, .022, .13 + hh * .75, "lack_schwarz")
        b.box(-.025, .010, .01, .025, .030, .13 + hh * .5, "edelstahl")
        b.prism(ki.rrect(-.11, -.08, .11, .09, .02, 4), [], 0, .010, plan(), "edelstahl")
        return b

    def tasten():
        b = MeshBuilder()
        b.box(-.215, -.065, 0, .215, .065, .010, "lack_weiss")
        for j in range(5):
            for i in range(17):
                a = -.206 + i * .0243
                if j == 0 and 4 <= i <= 9:
                    continue
                b.box(a, -.060 + j * .0243, .010, a + .021, -.060 + j * .0243 + .021, .0135, "k_grau")
        b.box(-.206 + 4 * .0243, -.060, .010, -.206 + 10 * .0243 - .003, -.039, .0135, "k_grau")
        return b

    def nager():
        b = MeshBuilder()
        loft(b, [ellipse_ring(0, 0, .030 * k, .052 * k, zz, 2.4, 20) for k, zz in ((.9, 0), (1, .006), (.96, .018), (.7, .030), (.3, .035))], "lack_weiss")
        b.box(-.002, -.040, .028, .002, -.018, .0345, "k_grau")
        return b
    q.fix(piece(f"bildschirm_{w}", f, .0015), solid=False)
    q.fix(piece("tastatur", tasten, .0008), 0, -.27, .0005, solid=False)
    if maus:
        lose(q, piece("maus", nager, 0), .29, -.27, .0005, .1, .1)
    q.geraet("tv", None, 0, -.0205, .138 + hh / 2, w=w - .012, h=hh - .008)


def buerostuhl(o, m="leder", x=0, y=0, rot=0.0, sitz=.47):
    """Drehstuhl: Fußkreuz fest, Sitz dreht sich auf E. Front -y."""
    q = o.neu(x, y, 0, rot)

    def fuss():
        b = MeshBuilder()
        for i in range(5):
            a = 72 * i + 18
            def arm(p):
                p.prism([(0, .085), (.29, .058), (.30, .070), (.29, .078), (0, .125)], [], -.017, .017, lambda u, v, d: (u, d, v), "edelstahl")
                for s in (-1, 1):
                    scheibe(p, .026, .018, "gummi", .285, s * .014 + (.009 if s > 0 else -.009) - .009 * 1, .026, 90, n=14)
                p.tube([(.285, 0, .05), (.285, 0, .07)], .008, "lack_schwarz", 8)
            an(b, arm, rz=a)
        b.lathe([(.034, .08), (.034, .20), (.030, .21), (.018, .215), (.018, sitz - .09)], 0, 0, "lack_schwarz", 18)
        return b

    def schale():
        b = MeshBuilder()
        z = sitz
        polster(b, -.245, -.25, z - .055, .245, .235, z + .02, .032, m, .014)
        b.box(-.10, -.12, z - .09, .10, .12, z - .05, "lack_schwarz")
        b.tube([(0, .10, z - .07), (0, .27, z - .06), (0, .315, z + .02), (0, .30, z + .18)], .016, "edelstahl", 10)
        an(b, lambda p: polster(p, -.225, -.27, -.03, .225, .27, .03, .028, m, .012), 0, .285, z + .40, 97)
        for s in (-1, 1):
            b.tube(ki.fein([(s * .20, .02, z - .06), (s * .285, .02, z - .05), (s * .300, .02, z + .05), (s * .300, .02, z + .19)], 4), .012, "edelstahl", 10)
            polster(b, s * .300 - .030, -.13, z + .19, s * .300 + .030, .13, z + .215, .012, "gummi")
        b.tube([(.11, -.02, z - .075), (.24, -.02, z - .085)], .006, "lack_schwarz", 8)
        return b
    q.fix(piece(f"fusskreuz_{sitz}", fuss, 0))
    q.move(piece(f"drehstuhl_{m}_{sitz}", schale, 0), 0, 0, 0, ("dreh", 110))


def schalenstuhl(o, m="lack_weiss", x=0, y=0, rot=0.0, holz="kiefer"):
    """Stuhl mit geformter Sitzschale auf Holzbeinen, greifbar. Front -y."""
    def f():
        b = MeshBuilder()
        prof = ki.smooth([(-.235, .430, 0), (-.20, .452, 0), (-.08, .440, 0), (.08, .425, 0), (.165, .455, 0), (.205, .54, 0), (.235, .67, 0), (.262, .815, 0)], 3)
        breit = [.185, .222, .238, .238, .232, .226, .205, .150]
        N = len(prof) - 1

        def fl(u, v):
            t = v * N
            i = min(int(t), N - 1)
            p = prof[i].lerp(prof[i + 1], t - i)
            s = v * 7
            k = min(int(s), 6)
            w = breit[k] + (breit[k + 1] - breit[k]) * (s - k)
            q = u * 2 - 1
            hoch = max(0, min(1, (v - .42) / .25))
            return q * w, p.x - .075 * hoch * abs(q) ** 2.2, p.y + .045 * (1 - hoch) * abs(q) ** 2.6
        ki.slab(b, fl, 14, 20, .011, m, m)
        for s in (-1, 1):
            for t in (-1, 1):
                ki.leg(b, s * .120, t * .125, s * .235, t * .215 + (.02 if t > 0 else .0), .405, .016, .011, holz, 12)
            b.tube([(s * .125, -.13, .408), (s * .125, .13, .408)], .007, "schmiedeeisen", 8)
        for t in (-1, 1):
            b.tube([(-.125, t * .125, .408), (.125, t * .125, .408)], .007, "schmiedeeisen", 8)
        for a in (1, -1):
            b.tube([(-.16, a * .15, .28), (.16, -a * .15, .28)], .004, "schmiedeeisen", 6)
        return b
    lose(o, piece(f"schalenstuhl_{m}_{holz}", f, 0), x, y, 0, rot, 4)


def ordner(o, n=8, x=0, y=0, z=0, seed=0, farben=("lack_grau", "lack_schwarz", "k_taube")):
    """Reihe stehender Ordner, linke Kante bei x."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for i in range(n):
            m, a = r.choice(farben), i * .078
            b.box(a, -.28, 0, a + .003, 0, .315, m)
            b.box(a + .071, -.28, 0, a + .074, 0, .315, m)
            b.box(a, -.283, 0, a + .074, -.28, .315, m)
            b.box(a + .006, -.27, .006, a + .068, -.01, .302, "papier")
            b.box(a + .010, -.2842, .15, a + .064, -.283, .28, "papier")
            for k in range(3):
                b.box(a + .016, -.2848, .25 - k * .025, a + r.uniform(.035, .058), -.2842, .256 - k * .025, "lack_grau")
            scheibe(b, .013, .002, "edelstahl", a + .037, -.283, .06, 90, n=14)
        return b
    o.fix(piece(f"ordner_{n}_{seed}_{farben[0]}", f, 0), x, y, z, solid=False)


def planrollen(o, x=0, y=0, z=0, n=6, seed=0):
    """Drahtkorb mit Planrollen."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        b.lathe([(.13, 0), (.13, .006), (.02, .007)], 0, 0, "schmiedeeisen", 20)
        for zz in (.01, .15, .30, .42):
            b.tube([(.14 * math.cos(TAU * k / 20), .14 * math.sin(TAU * k / 20), zz) for k in range(21)], .003, "schmiedeeisen", 5)
        for k in range(14):
            a = TAU * k / 14
            b.tube([(.13 * math.cos(a), .13 * math.sin(a), 0), (.14 * math.cos(a), .14 * math.sin(a), .42)], .002, "schmiedeeisen", 4)
        for i in range(n):
            a = TAU * i / n + .3
            l, q = r.uniform(.72, .98), r.uniform(.020, .030)
            c = (.062 * math.cos(a), .062 * math.sin(a), .010)
            def rolle(p):
                p.lathe([(q * .55, .004), (q, 0), (q, l), (q * .55, l - .004), (q * .5, l * .5)], 0, 0, "papier", 14)
                p.lathe([(q + .0012, l * .4), (q + .0012, l * .4 + .012)], 0, 0, ("seil_rot", "lack_blau", "k_grau")[i % 3], 14)
            an(b, rolle, *c, rx=r.uniform(-4, 4), ry=r.uniform(1, 5), rz=GRAD(0) + math.degrees(a))
        return b
    o.fix(piece(f"planrollen_{n}_{seed}", f, 0), x, y, z)


PROBEN = ("ziegel_rot", "eiche", "marmor", "granit", "messing", "eiche_dunkel", "boden_terrazzo", "leder", "kork", "schiefer", "stoff_salbei", "edelstahl",
          "k_ziegel", "sandstein", "fliesen_gruen", "kiefer", "marmor_dunkel", "stoff_senf", "kupfer", "k_nebel", "ziegel_gelb", "teppich_blau", "zink", "boden_terra")


def materialwand(o, w=1.6, hh=1.0, z=1.55):
    """Musterwand mit Baustoffproben auf Leisten; einzelne Muster liegen greifbar davor."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.018, z - hh / 2, w / 2, 0, z + hh / 2, "kiefer")
        n, k = 6, 4
        p, q = (w - .06) / n, (hh - .06) / k
        for j in range(k):
            zz = z - hh / 2 + .03 + j * q
            b.box(-w / 2 + .02, -.050, zz, w / 2 - .02, -.018, zz + .012, "eiche_dunkel")
            for i in range(n):
                m = PROBEN[(j * n + i) % len(PROBEN)]
                x = -w / 2 + .03 + i * p + p * .10
                an(b, lambda c: c.box(0, -.013, 0, p * .80, 0, q * .76, m), x, -.020, zz + .012, rx=2)
                b.box(x + p * .15, -.0505, zz + .002, x + p * .60, -.050, zz + .010, "papier")
        return b
    o.fix(piece(f"materialwand_{w}_{hh}_{z}", f, .001), solid=False)


def musterplatte(m, w=.12, d=.12, t=.012):
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -d / 2, 0, w / 2, d / 2, t, m)
        return b
    return piece(f"muster_{m}_{w}_{d}", f, .0015)


def stahltraeger(o, l, hh=.20, m="lack_anthrazit"):
    """Doppel-T-Träger unter der Decke, Oberkante im Ursprung, Mitte."""
    def f():
        b, w = MeshBuilder(), hh * .5
        p = [(-w / 2, 0), (w / 2, 0), (w / 2, -.012), (.006, -.016), (.006, -hh + .016), (w / 2, -hh + .012), (w / 2, -hh), (-w / 2, -hh), (-w / 2, -hh + .012), (-.006, -hh + .016), (-.006, -.016), (-w / 2, -.012)]
        b.prism(p, [], -l / 2, l / 2, side(), m)
        for x in (-l / 2 + .006, l / 2 - .012):
            b.box(x, -w / 2 - .03, -hh - .04, x + .006, w / 2 + .03, 0, m)
            for y in (-.05, .05):
                for z in (-.04, -hh + .02):
                    scheibe(b, .010, .010, m, x + (.006 if x < 0 else -.010), y * .9, z, 0, 90, n=6)
        return b
    o.fix(piece(f"traeger_{l:.2f}_{hh}", f, 0), solid=False)


def luftkanal(o, l, r=.13, auslass=3):
    """Wickelfalzrohr unter der Decke mit Auslässen, Achse x, Mitte im Ursprung."""
    def f():
        b = MeshBuilder()
        q = MeshBuilder()
        n = round(l / .12)
        p = [(r * .98, 0)]
        for i in range(n):
            a = i * l / n
            p += [(r, a + .004), (r, a + l / n - .010), (r + .005, a + l / n - .006), (r + .005, a + l / n - .002)]
        q.lathe(p + [(r * .98, l)], 0, 0, "zink", 24)
        b.add(q, T3(-l / 2, 0, 0, ry=90))
        for i in range(auslass):
            x = (i + .5) * l / auslass - l / 2
            b.box(x - .16, -.05, -r - .035, x + .16, .05, -r + .02, "zink")
            for k in range(5):
                b.box(x - .15, -.042 + k * .018, -r - .037, x + .15, -.036 + k * .018, -r - .030, "lack_schwarz")
        for i in range(max(2, round(l / 1.6))):
            x = (i + .5) * l / max(2, round(l / 1.6)) - l / 2 + .3
            b.tube([(x, (r + .008) * math.cos(TAU * k / 20), (r + .008) * math.sin(TAU * k / 20)) for k in range(21)], .006, "lack_anthrazit", 5)
            b.tube([(x, 0, r), (x, 0, r + .35)], .004, "lack_anthrazit", 6)
        return b
    o.fix(piece(f"luftkanal_{l:.2f}_{r}", f, 0), solid=False)


def stahlglas(o, l, hh, m="lack_schwarz", sprossen=4, ab=.0):
    """Trennwand aus Stahlprofilen und Glas, Ursprung Mitte."""
    def f():
        b = MeshBuilder()
        frame_rect(b, -l / 2, ab, l / 2, hh, .045, -.022, .022, m)
        n = max(1, round(l / .62))
        for i in range(1, n):
            x = -l / 2 + i * l / n
            b.box(x - .014, -.020, ab + .045, x + .014, .020, hh - .045, m)
        for j in range(1, sprossen):
            z = ab + (hh - ab) * j / sprossen
            b.box(-l / 2 + .045, -.018, z - .011, l / 2 - .045, .018, z + .011, m)
        b.box(-l / 2 + .02, -.003, ab + .02, l / 2 - .02, .003, hh - .02, "glas")
        b.box(-l / 2 + .045, -.010, ab + .045, l / 2 - .045, .010, ab + (hh - ab) / sprossen - .010, m)
        return b
    o.fix(piece(f"stahlglas_{l:.2f}_{hh}_{sprossen}", f, .002))


def espresso(o, x=0, y=0, z=.9, m="edelstahl"):
    """Siebträgermaschine; E am Dampfrad lässt Wasser laufen."""
    q = o.neu(x, y, z)

    def f():
        b = MeshBuilder()
        b.prism(ki.rrect(-.38, .05, 0, .40, .03, 4), [], -.165, .165, side(), m)
        b.box(-.15, -.40, 0, .15, -.02, .055, m)
        b.box(-.14, -.395, .055, .14, -.18, .060, "lack_schwarz")
        for i in range(9):
            b.box(-.13 + i * .03, -.39, .060, -.118 + i * .03, -.19, .063, "edelstahl")
        b.box(-.145, -.3801, .10, .145, -.20, .26, "lack_schwarz")
        for s in (-1, 1):
            b.box(s * .155 - .012, -.41, 0, s * .155 + .012, -.36, .395, "lack_petrol")
        b.lathe([(.036, .262), (.040, .245), (.040, .225), (.034, .218)], 0, -.285, "edelstahl", 24)
        b.lathe([(.033, .220), (.036, .205), (.034, .188), (.012, .180), (.010, .165)], 0, -.285, "messing", 24)
        b.tube([(0, -.31, .200), (0, -.42, .192)], .010, "lack_schwarz", 10)
        b.tube([(0, -.42, .192), (0, -.47, .188)], .014, "eiche_dunkel", 12)
        b.tube([(.10, -.33, .27), (.125, -.36, .22), (.128, -.37, .12)], .005, "edelstahl", 8)
        for a, r in ((-.07, .024), (.07, .024)):
            scheibe(b, r, .006, "papier", a, -.380, .335, 90)
            reif(b, [(r - .001, 0), (r + .004, 0), (r + .004, .009), (r - .001, .009)], "messing", a, -.380, .335, 90, n=20)
            b.box(a - .001, -.3875, .335, a + .001, -.3862, .352, "lack_rot")
        for i in range(4):
            for j in range(2):
                b.lathe([(.022, .400), (.034, .448), (.034, .452), (.030, .452), (.020, .406)], -.115 + i * .076, -.28 + j * .10, "porzellan", 14)
        for sx in (-1, 1):
            for yy in (-.36, -.05):
                b.lathe([(.014, -.0), (.014, .01)], sx * .13, yy, "gummi", 10)
        return b
    q.fix(piece("espressomaschine_" + m, f, .0015), 0, 0, 0, solid=False)
    n = q.move(piece("hahn", _hebel_, 0), .12, -.31, .395, ("dreh", 75))
    q.geraet("wasser", n, 0, -.285, .165, l=.10)


def _hebel_():
    b = MeshBuilder()
    b.lathe([(.013, -.004), (.013, .018), (.024, .022), (.024, .032), (.006, .036)], 0, 0, "messing", 14)
    b.box(-.006, -.045, .024, .006, .0, .032, "messing")
    return b


# ---- Küchenzeilen --------------------------------------------------------------------------------------------
def griffblatt(w, hh, m, band=None, quer=False):
    """Glatte Front mit Stangengriff; Ursprung wie front_panel."""
    b, g = MeshBuilder(), .002
    b.box(g, -.019, g, w - g, 0, hh - g, m)
    if band and not quer:
        x = w - .045 if band == "l" else .045
        z0, z1 = (hh - .24, hh - .06) if hh < .82 else (hh * .42, hh * .62)
        p = [(x, -.018, z0), (x, -.044, z0), (x, -.044, z1), (x, -.018, z1)]
    else:
        l = min(.32, w * .6)
        z = hh - .035 if hh > .16 else hh / 2
        p = [(w / 2 - l / 2, -.018, z), (w / 2 - l / 2, -.044, z), (w / 2 + l / 2, -.044, z), (w / 2 + l / 2, -.018, z)]
    b.tube(p, .0055, "edelstahl", 8)
    if band == "r":
        b.v = [(q[0] - w, q[1], q[2]) for q in b.v]
    return b


def schublade(w, hh, d, m, glatt):
    if not glatt:
        return drawer(w, hh, d, m)
    b = griffblatt(w, hh, m)
    a, c, tt = .024, w - .024, .012
    for q in ((a, -.001, a + tt, d - .04), (c - tt, -.001, c, d - .04), (a + tt, d - .04 - tt, c - tt, d - .04)):
        b.box(q[0], q[1], .02, q[2], q[3], hh - .04, "eiche")
    b.box(a + tt, -.001, .02, c - tt, d - .04 - tt, .03, "eiche")
    return b


def zeile(o, teile, m="lack_weiss", platte="marmor", rueck=None, oben=(), glatt=True, d=.58, rh=.55, hang=.70, metall="edelstahl", insel=False):
    """Küchen- oder Praxiszeile, Ursprung links unten an der Wand, Front -y. teile = [(Breite, Art)]:
    l, r Tür; lr Doppeltür; lade drei Schubladen; spuele Doppeltür mit Becken und Hahn; herd Backofen mit Kochfeld; gs Geschirrspüler; luecke.
    oben = [(x, Breite, Band)] Hängeschränke. Gibt die Gesamtlänge zurück."""
    x, H_, S = 0.0, .86, .10
    art = "g" if glatt else "k"
    tuer = (lambda w, hh, band: griffblatt(w, hh, m, band)) if glatt else (lambda w, hh, band: front_panel(w, hh, m, band))
    loecher, felder = [], []
    for w, k in teile:
        if k != "luecke":
            if k == "herd":
                def ofen():
                    b = carcass(w, H_, d, m, shelves=(), plinth=S)
                    b.box(.02, -d + .004, .70, w - .02, -.02, .72, "lack_schwarz")
                    b.box(.02, -d - .018, .72, w - .02, -d + .004, H_ - .004, "lack_schwarz")
                    for i in range(4):
                        scheibe(b, .018, .022, "edelstahl", w / 2 + (i - 1.5) * .09, -d - .018, .785, 90, n=18)
                    for q in ((.02, -d + .02, .20, .04, -.03, .70), (w - .04, -d + .02, .20, w - .02, -.03, .70), (.04, -.05, .20, w - .04, -.03, .70), (.02, -d + .02, .17, w - .02, -.03, .20)):
                        b.box(*q, "lack_anthrazit")
                    for z in (.34, .50):
                        for i in range(9):
                            y = -d + .06 + i * .05
                            b.tube([(.04, y, z), (w - .04, y, z)], .003, "edelstahl", 5)
                    b.box(.0, -d - .018, S, w, -d, .165, m)
                    return b

                def klappe():
                    b = MeshBuilder()
                    frame_rect(b, -w / 2 + .012, 0, w / 2 - .012, .52, .06, -.030, 0, "lack_schwarz")
                    b.box(-w / 2 + .06, -.024, .05, w / 2 - .06, -.016, .48, "aquariumglas")
                    b.tube([(-w / 2 + .07, -.03, .485), (-w / 2 + .07, -.065, .485), (w / 2 - .07, -.065, .485), (w / 2 - .07, -.03, .485)], .008, "edelstahl", 10)
                    return b
                o.fix(piece(f"ofen_{w}_{m}_{d}", ofen, .0012), x)
                o.move(piece(f"ofenklappe_{w}", klappe, .001), x + w / 2, -d - .002, .175, ("kipp", 82))
                felder.append((x, w))
            else:
                b_ = f"{w}_{m}_{d}_{art}"
                o.fix(piece("unter_" + b_, lambda: carcass(w, H_, d, m, shelves=(), plinth=S), .001), x)
                if k == "lade":
                    z = S
                    for a in (.30, .28, .18):
                        o.move(piece(f"auszug_{b_}_{a}", lambda: schublade(w, a, d, m, glatt), .0012), x, -d, z, ("zug", 36))
                        z += a
                elif k == "gs":
                    def kl():
                        b = griffblatt(w, H_ - S, m)
                        b.v = [(p[0] - w / 2, p[1], p[2]) for p in b.v]
                        b.box(-w / 2 + .02, .0, .03, w / 2 - .02, .03, H_ - S - .03, "edelstahl")
                        return b
                    o.move(piece("gsfront_" + b_, kl, .0012), x + w / 2, -d, S, ("kipp", 80))
                elif k in ("lr", "spuele"):
                    for band, px in (("l", x), ("r", x + w)):
                        o.move(piece(f"tuer2_{b_}_{band}", lambda: tuer(w / 2, H_ - S, band), .0012), px, -d, S, ("dreh", -90 if band == "l" else 90))
                else:
                    o.move(piece(f"tuer1_{b_}_{k}", lambda: tuer(w, H_ - S, k), .0012), x if k == "l" else x + w, -d, S, ("dreh", -90 if k == "l" else 90))
                if k == "spuele":
                    loecher.append((x + w / 2, w))
        x += w
    L = x

    def tafel_():
        b = MeshBuilder()
        ho = [rect(c - .20, -.47, c + .20, -.13) for c, _ in loecher]
        b.prism(rect(-.01, -d - .03, L + .01, .30 if insel else 0), ho, H_, H_ + .038, plan(), platte)
        for c, _ in loecher:
            for q in ((c - .206, -.476, c - .20, -.124), (c + .20, -.476, c + .206, -.124), (c - .20, -.476, c + .20, -.47), (c - .20, -.13, c + .20, -.124)):
                b.box(q[0], q[1], .70, q[2], q[3], H_ + .040, metall)
            b.box(c - .206, -.476, .695, c + .206, -.124, .70, metall)
            b.lathe([(.028, .7005), (.028, .703), (.002, .704)], c, -.30, "lack_schwarz", 16)
            b.lathe([(.024, H_ + .038), (.024, H_ + .046), (.014, H_ + .050)], c, -.075, metall, 16)
            b.tube([(c, -.075, H_ + .04), (c, -.075, H_ + .24)] + [(c, -.155 + .08 * math.cos(a), H_ + .24 + .08 * math.sin(a)) for a in (.4, .8, 1.2, 1.57, 2.0, 2.4, 2.8, 3.14)] + [(c, -.235, H_ + .20)], .011, metall, 10)
        for fx, w in felder:
            b.box(fx + .02, -d + .03, H_ + .038, fx + w - .02, -.05, H_ + .043, "lack_schwarz")
            for a, y, q in ((.27, .28, .10), (.73, .28, .08), (.27, .73, .075), (.73, .73, .095)):
                kx, ky = fx + w * a, -d + (d - .04) * y + .01
                reif(b, [(q - .003, H_ + .0432), (q, H_ + .0432), (q, H_ + .0437), (q - .003, H_ + .0437)], "lack_grau", kx, ky, n=28)
        if rueck:
            b.box(-.01, -.012, H_ + .038, L + .01, 0, H_ + .04 + rh, rueck)
        return b
    o.fix(piece(f"zeilenplatte_{L:.2f}_{platte}_{rueck}_{'_'.join(k for _, k in teile)}_{insel}_{rh}", tafel_, .0015))
    for c, _ in loecher:
        n = o.move(piece("hahn", _hebel_, 0), c + .09, -.075, H_ + .038, ("dreh", 75))
        o.geraet("wasser", n, c, -.235, H_ + .20, l=.355)
    for fx, w in felder:
        for a, y, q in ((.27, .28, .10), (.73, .73, .095)):
            o.geraet("herd", None, fx + w * a, -d + (d - .04) * y + .01, H_ + .046, r=q)
    for ox, w, band in oben:
        o.fix(piece(f"ober_{m}_{w}_{hang}", lambda: carcass(w, hang, .32, m, shelves=(.5,)), .001), ox, 0, 1.45)
        o.move(piece(f"obertuer_{m}_{w}_{hang}_{band}_{art}", lambda: tuer(w, hang, band), .0012), ox if band == "l" else ox + w, -.32, 1.45, ("dreh", -90 if band == "l" else 90))
    return L


def einbaukuehl(o, m="lack_weiss", hh=2.05, w=.60):
    """Hoher Einbaukühlschrank mit Gefrierfach; Fächer mit Vorräten. Ursprung links unten."""
    def f():
        b = carcass(w, hh, .60, m, shelves=(), plinth=.10)
        for q in ((.02, -.56, .74, .035, -.02, hh - .03), (w - .035, -.56, .74, w - .02, -.02, hh - .03), (.035, -.035, .74, w - .035, -.02, hh - .03), (.02, -.56, .725, w - .02, -.02, .74), (.02, -.56, hh - .035, w - .02, -.02, hh - .02)):
            b.box(*q, "porzellan")
        for z in (.98, 1.24, 1.50, 1.74):
            b.box(.035, -.54, z, w - .035, -.04, z + .006, "aquariumglas")
        b.box(.05, -.52, .75, w - .05, -.06, .93, "aquariumglas")
        b.box(.06, -.03, hh - .10, w - .06, -.028, hh - .06, "leuchtweiss")
        return b
    o.fix(piece(f"kuehl_{m}_{hh}", f, .001))
    o.move(piece(f"kuehltuer_glatt_{m}_{hh}", lambda: griffblatt(w, hh - .72, m, "l"), .0012), 0, -.60, .72, ("dreh", -105))
    o.move(piece(f"frostlade_{m}", lambda: schublade(w, .62, .54, m, True), .0012), 0, -.60, .10, ("zug", 36))
    o.p("long_life_food", w / 2, -.30, .986, 0, solid=False, scale=.75)
    o.p("food_apple_01", .16, -.26, .752, 0, solid=False)
    o.p("lemon", .30, -.30, .752, 60, solid=False)
    o.p("wine_bottles_01", .42, -.24, 1.246, 0, only=["champagne"], solid=False, scale=.68)
    o.p("carrot_cake", .22, -.30, 1.506, 0, solid=False, scale=.9)


def topf(b, x, y, z, r, hh, m="messing", griff="messing"):
    b.lathe([(r * .94, z), (r, z + .008), (r, z + hh), (r + .004, z + hh + .002), (r - .004, z + hh + .002), (r - .005, z + .010), (.001, z + .009)], x, y, m, 26)
    for s in (-1, 1):
        b.tube([(x + s * r * .98, y - .03, z + hh * .75), (x + s * (r + .035), y - .025, z + hh * .80), (x + s * (r + .035), y + .025, z + hh * .80), (x + s * r * .98, y + .03, z + hh * .75)], .005, griff, 6)


def raumtext(o, txt, size, x, y, z, m="lack_schwarz", font="Playfair", tief=.004):
    o.fix(h.text_mesh(txt, size, m, tief, font), x, y, z, solid=False)


# ==== Musik ===================================================================================================
def versatz(p, d):
    """Umriss (gegen den Uhrzeigersinn) um d nach innen versetzt."""
    out, n = [], len(p)
    for i in range(n):
        a, b_, c = Vector2(p[i - 1]), Vector2(p[i]), Vector2(p[(i + 1) % n])
        u, v = (b_ - a).normalized(), (c - b_).normalized()
        k = Vector2((-u.y - v.y, u.x + v.x)).normalized()
        q = max(.35, k.dot(Vector2((-u.y, u.x))))
        out.append((b_.x + k.x * d / q, b_.y + k.y * d / q))
    return out


def tasten(b, x0, y0, z, n=52, p=.0235, tief=.145):
    """Klaviatur mit n weißen Tasten."""
    for i in range(n):
        b.box(x0 + i * p + .0005, y0, z - .018, x0 + (i + 1) * p - .0005, y0 + tief, z, "porzellan")
        if (i + 5) % 7 in (0, 1, 3, 4, 5) and i < n - 1:
            c = x0 + (i + 1) * p
            b.prism([(c - .0055, z), (c + .0055, z), (c + .0045, z + .011), (c - .0045, z + .011)], [], -(y0 + .050), -(y0 + tief), front(), "lack_schwarz")


def noten(b, w, hh, seed=1):
    """Notenblatt in der xy-Ebene, Mitte im Ursprung."""
    r = random.Random(seed)
    b.box(-w / 2, -hh / 2, 0, w / 2, hh / 2, .0008, "papier_creme")
    for i in range(6):
        y = hh / 2 - .035 - i * (hh - .05) / 6
        for k in range(5):
            linie(b, -w / 2 + .012, y - k * .0036, w / 2 - .012, y - k * .0036, .0005)
        for k in range(12):
            x, zz = -w / 2 + .025 + k * (w - .04) / 12, y - r.uniform(0, .0144)
            kreis(b, x, zz, .0012, .0024, n=6)
            linie(b, x + .002, zz, x + .002, zz + .011, .0007)


def fluegel(o, m="lack_schwarz"):
    """Stutzflügel 1,50 × 1,95 m mit offenem Deckel; die Klaviatur spielt, die Tastenklappe lässt sich schließen. Spieler sitzt bei -y."""
    kurve = ki.smooth([(.75, .30, 0), (.75, .62, 0), (.735, .82, 0), (.655, 1.02, 0), (.50, 1.17, 0), (.31, 1.31, 0), (.14, 1.48, 0), (.0, 1.68, 0), (-.15, 1.85, 0), (-.38, 1.94, 0), (-.60, 1.90, 0), (-.725, 1.76, 0), (-.75, 1.55, 0)], 4)
    um = [(p.x, p.y) for p in kurve] + [(-.75, .30)]

    def koerper():
        b = MeshBuilder()
        inn = versatz(um, .042)
        b.prism(um, [inn], .60, .97, plan(), m)
        b.prism(inn, [], .62, .64, plan(), "eiche_dunkel")
        b.prism(versatz(um, .040), [], .80, .815, plan(), "kiefer")
        b.sweep(um, [(-.004, .955), (.004, .955), (.004, .972), (-.004, .972)], plan(), m, closed=True)
        ga = versatz(um, .075)                                # Gussplatte mit Öffnungen
        ga = [(x, max(y, .50)) for x, y in ga]
        loecher = [[(x + .055 * math.cos(TAU * k / 14), y + q * math.sin(TAU * k / 14)) for k in range(14)] for x, y, q in ((-.52, 1.28, .30), (-.33, 1.30, .26), (-.12, 1.15, .22), (.08, 1.02, .16), (.27, .94, .12))]
        b.prism(ga, loecher, .845, .862, plan(), "messing")
        for i in range(60):                                   # Saiten
            x = -.64 + i * 1.28 / 59
            ende = max((y for a, c in zip(ga, ga[1:]) for y in [a[1] + (c[1] - a[1]) * ((x - a[0]) / (c[0] - a[0] or 1))] if min(a[0], c[0]) <= x <= max(a[0], c[0])), default=.9)
            schraeg = .12 * (1 - i / 59)
            linie(b, x, .52, x + schraeg * .3, max(.72, ende - .07), .0022 if i < 18 else .0011, "messing" if i < 18 else "edelstahl", .880)
            b.lathe([(.0035, .862), (.0035, .888)], x, .515 + (i % 3) * .012, "edelstahl", 6)
            if i % 2 == 0:
                b.box(x - .008, .66, .884, x + .008, .69, .915, "lack_schwarz")
        b.tube([(-.62, 1.52, .885), (-.30, 1.30, .885), (.20, .98, .885), (.60, .80, .885)], .010, "eiche", 8)
        b.box(-.71, .40, .82, .71, .49, .90, "eiche_dunkel")
        # Klaviaturrahmen
        b.box(-.75, .0, .60, .75, .30, .650, m)
        for s in (-1, 1):
            b.prism([(0, .65), (0, .755), (.05, .785), (.26, .800), (.30, .97), (.34, .97), (.34, .65)], [], s * .75 - (.115 if s > 0 else 0), s * .75 + (.115 if s < 0 else 0), side(), m)
        b.box(-.635, .0, .650, .635, .022, .690, m)
        b.box(-.635, .175, .650, .635, .30, .735, m)
        b.box(-.635, .295, .735, .635, .34, .955, m)
        b.box(-.61, .172, .7352, .61, .182, .7385, "seil_rot")
        # Beine, Pedale
        for x, y in ((-.62, .22), (.62, .22), (-.42, 1.60)):
            loft(b, [[(p[0], p[1], z) for p in ki.rrect(x - q, y - q, x + q, y + q, .012, 2)] for q, z in ((.022, .055), (.030, .10), (.028, .13), (.048, .50), (.058, .54), (.058, .60))], m)
            b.lathe([(.020, .035), (.026, .045), (.026, .058)], x, y, "messing", 14)
            scheibe(b, .024, .022, "messing", x - .011, y + .008, .024, 0, 90, n=16)
        for s in (-1, 1):
            b.tube(ki.fein([(s * .10, .38, .60), (s * .13, .38, .45), (s * .07, .38, .28), (s * .09, .38, .12)], 4), .014, m, 10)
        b.box(-.14, .30, .075, .14, .44, .125, m)
        for i in (-1, 0, 1):
            b.tube([(i * .07, .31, .10), (i * .07, .20, .085)], .008, "messing", 8)
            loft(b, [ellipse_ring(i * .07, .17, .017 * k, .045, z, 2.2, 14) for k, z in ((.8, .078), (1, .082), (.8, .092))], "messing")
        b.tube([(0, .42, .12), (0, .80, .60)], .008, "messing", 8)
        # Notenpult mit Noten
        an(b, lambda q: (q.box(-.33, 0, 0, .33, .014, .24, m), q.box(-.35, -.045, -.012, .35, .014, 0, m)), 0, .42, .975, rx=-16)
        an(b, lambda q: noten(q, .22, .30, 3), -.115, .455, 1.128, rx=74)
        an(b, lambda q: noten(q, .22, .30, 4), .112, .455, 1.128, rx=74)
        # Deckel offen, Stütze
        q = MeshBuilder()
        gross = versatz(um, -.012)
        q.prism([(x + .762, y) for x, y in gross if y > .60] + [(0, .60), (1.524, .60)], [], 0, .018, plan(), m)
        b.add(q, T3(-.762, 0, .975, ry=-36))
        b.tube([(.715, .86, .93), (.31, .86, 1.745)], .010, m, 10)
        q = MeshBuilder()                                     # vorderer Deckelteil, umgeklappt
        q.box(0, .62, .020, 1.50, .95, .036, m)
        b.add(q, T3(-.762, 0, .975, ry=-36))
        for y in (.75, 1.45):
            b.box(-.768, y - .04, .955, -.752, y + .04, .985, "messing")
        return b
    o.fix(piece("fluegel_" + m, koerper, .0015), 0, 0)
    raumtext(o, "Lindner & Fils", .042, 0, .293, .845, "schriftgold", "Playfair", .0008)

    def tast():
        b = MeshBuilder()
        tasten(b, -.611, -.150, .012)
        return b

    def klappe():
        b = MeshBuilder()
        b.prism([(0, 0), (0, .115), (-.012, .125), (-.024, .115), (-.016, 0)], [], -.632, .632, side(), m)
        return b
    n = o.move(piece("klaviatur", tast, 0), 0, .175, .716, ("kipp", 1))
    o.geraet("klang", n, 0, .8, .9, datei="klavier")
    n = o.move(piece("tastenklappe_" + m, klappe, .002), 0, .188, .745, ("kipp", 82))
    o.geraet("klang", n, 0, .2, .75, datei="holz")


def klavierbank(o, x, y, m="lack_schwarz"):
    def f():
        b = MeshBuilder()
        polster(b, -.37, -.17, .43, .37, .17, .505, .022, "leder", .010)
        b.box(-.36, -.16, .38, .36, .16, .435, m)
        for s in (-1, 1):
            for t in (-1, 1):
                loft(b, [[(p[0], p[1], z) for p in ki.rrect(s * .32 - q, t * .125 - q, s * .32 + q, t * .125 + q, .006, 2)] for q, z in ((.015, 0), (.026, .38))], m)
        for i in range(8):
            for j in range(3):
                b.lathe([(.007, .512), (.004, .518), (.0005, .519)], -.29 + i * .083, -.10 + j * .10, "lack_schwarz", 8)
        return b
    lose(o, piece("klavierbank", f, 0), x, y, 0, 0, 9)


def trommel(b, r, l, x, y, z, m, rx=0, ry=0, rz=0, fell="stoff_weiss", boeckchen=8, ring="edelstahl"):
    """Kessel mit Reifen, Fell und Spannböckchen; Achse z, Unterkante im Ursprung."""
    def f(q):
        reif(q, [(r - .006, .012), (r, .012), (r, l - .012), (r - .006, l - .012)], m, n=36)
        for z0 in (0, l - .022):
            reif(q, [(r - .004, z0), (r + .010, z0), (r + .010, z0 + .022), (r - .004, z0 + .022)], ring, n=36)
        q.lathe([(.001, l - .008), (r - .005, l - .007), (r - .004, l - .010)], 0, 0, fell, 36)
        q.lathe([(r - .004, .010), (r - .005, .007), (.001, .008)], 0, 0, fell, 36)
        for i in range(boeckchen):
            a = TAU * i / boeckchen
            c, s = math.cos(a), math.sin(a)
            q.tube([((r + .013) * c, (r + .013) * s, .004), ((r + .013) * c, (r + .013) * s, l - .002)], .0028, "edelstahl", 5)
            for zz in (l * .28, l * .72):
                q.lathe([(.008, zz - .018), (.010, zz - .012), (.010, zz + .012), (.008, zz + .018)], (r + .010) * c, (r + .010) * s, "edelstahl", 8)
    an(b, f, x, y, z, rx, ry, rz)


def becken_(r):
    b = MeshBuilder()
    p = [(.008, .020), (.030, .019), (.045, .008), (r * .5, .002), (r * .98, -.012), (r, -.0135), (r * .98, -.0145), (r * .5, -.0005), (.045, .005), (.030, .015), (.008, .016)]
    q = MeshBuilder()
    q.lathe(p, 0, 0, "messing", 40)
    for k in range(7):
        a = .09 + k * (r - .11) / 7
        q.lathe([(a, .0072 - .02 * a / r * .9), (a + .002, .0074 - .02 * a / r * .9)], 0, 0, "messing", 40) if False else None
    q.lathe([(.012, .018), (.018, .020), (.018, .032), (.004, .036)], 0, 0, "stoff_ziegel", 12)
    b.add(q)
    return b


def staender(b, x, y, z, m="edelstahl", breit=.24):
    """Beckenständer mit drei Beinen."""
    b.tube([(x, y, .16), (x, y, z * .6)], .012, m, 10)
    b.tube([(x, y, z * .55), (x, y, z)], .008, m, 8)
    for zz in (.30, z * .6):
        b.lathe([(.017, zz - .02), (.017, zz + .02)], x, y, m, 10)
    for k in range(3):
        a = TAU * k / 3 + .4
        c, s = math.cos(a), math.sin(a)
        b.tube([(x + .012 * c, y + .012 * s, .34), (x + breit * .8 * c, y + breit * .8 * s, .05), (x + breit * c, y + breit * s, .012)], .006, m, 6)
        b.tube([(x + .012 * c, y + .012 * s, .17), (x + breit * .55 * c, y + breit * .55 * s, .145)], .004, m, 6)
        scheibe(b, .013, .018, "gummi", x + breit * c, y + breit * s, 0, n=10)


def schlagzeug(o, m="lack_wein"):
    """Schlagzeug, Publikum bei -y. Trommeln und Becken klingen auf E."""
    def f():
        b = MeshBuilder()
        trommel(b, .28, .42, 0, .20, .305, m, 90, boeckchen=10, ring=m)
        for s in (-1, 1):
            b.tube([(s * .27, -.12, .34), (s * .40, -.20, .012)], .009, "edelstahl", 8)
            b.lathe([(.010, 0), (.012, .02)], s * .40, -.20, "gummi", 8)
        b.tube([(0, .02, .58), (0, .02, .74)], .014, "edelstahl", 10)
        b.tube([(-.13, .02, .73), (.13, .02, .73)], .011, "edelstahl", 10)
        for k in range(3):
            a = TAU * k / 3
            b.tube([(.50 + .215 * math.cos(a), .58 + .215 * math.sin(a), .0), (.50 + .215 * math.cos(a), .58 + .215 * math.sin(a), .48)], .007, "edelstahl", 8)
        b.tube([(-.32, .62, .20), (-.32, .62, .52)], .012, "edelstahl", 10)
        for k in range(3):
            a = TAU * k / 3 + .5
            c, s = math.cos(a), math.sin(a)
            b.tube([(-.32, .62, .30), (-.32 + .22 * c, .62 + .22 * s, .012)], .006, "edelstahl", 6)
            b.tube([(-.32, .62, .48), (-.32 + .17 * c, .62 + .17 * s, .53), (-.32 + .175 * c, .62 + .175 * s, .575)], .006, "edelstahl", 6)
        staender(b, -.66, .42, .97)
        staender(b, -.52, -.04, 1.19)
        staender(b, .62, .02, 1.10)
        for y0, x in ((.42, -.66), (.30, 0)):                 # Fußmaschinen
            an(b, lambda q: (q.box(-.045, 0, 0, .045, .27, .008, "edelstahl"), an(q, lambda p: p.box(-.040, 0, 0, .040, .24, .008, "lack_anthrazit"), 0, .02, .075, rx=-15)), x, y0 + .02, 0)
        b.tube([(0, .32, .06), (0, .27, .30)], .005, "edelstahl", 6)
        ki.ball(b, 0, .262, .315, .028, .028, .028, "stoff_weiss", 12)
        b.tube([(0, .32, .06), (.0, .32, .13)], .008, "edelstahl", 6)
        return b
    o.fix(piece("schlagzeug_" + m, f, 0))
    raumtext(o, "NACHTZUG", .062, 0, -.222, .315, "lack_schwarz", "Limelight", .001)

    def teil(name, r, l, x, y, z, rx, ry, datei="holz"):
        def g():
            b = MeshBuilder()
            trommel(b, r, l, 0, 0, 0, m if name != "snare" else "edelstahl", rx, ry, boeckchen=6)
            return b
        n = o.move(piece(f"{name}_{m}", g, 0), x, y, z, ("kipp", 1))
        o.geraet("klang", n, x, y, z + l, datei=datei)
    teil("tom_a", .150, .18, -.185, .04, .700, 14, 8)
    teil("tom_b", .165, .20, .185, .04, .690, 14, -8)
    teil("standtom", .200, .36, .50, .58, .27, 0, 0)
    teil("snare", .178, .135, -.32, .62, .565, 0, 0, "tippen")
    for nm, r, x, y, z, rx, ry, d in (("hihat_u", .175, -.66, .42, .915, 180, 0, None), ("hihat_o", .175, -.66, .42, .945, 0, 0, "klick"), ("crash", .20, -.52, -.04, 1.17, 12, 10, "gong"), ("ride", .25, .62, .02, 1.08, 12, -10, "gong")):
        def g():
            b = MeshBuilder()
            b.add(becken_(r), T3(rx=rx, ry=ry))
            return b
        if d is None:
            o.fix(piece(nm, g, 0), x, y, z, solid=False)
        else:
            n = o.move(piece(nm, g, 0), x, y, z, ("kipp", -9 if nm != "hihat_o" else 1))
            o.geraet("klang", n, x, y, z, datei=d)

    def hocker():
        b = MeshBuilder()
        polster(b, -.16, -.16, .44, .16, .16, .53, .035, "lack_schwarz", .008)
        b.tube([(0, 0, .16), (0, 0, .45)], .014, "edelstahl", 10)
        for k in range(3):
            a = TAU * k / 3 + .2
            c, s = math.cos(a), math.sin(a)
            b.tube([(0, 0, .34), (.21 * c, .21 * s, .012)], .009, "edelstahl", 8)
            scheibe(b, .016, .02, "gummi", .21 * c, .21 * s, 0, n=10)
        return b
    lose(o, piece("trommelhocker", hocker, 0), .02, 1.02, 0, .2, 5)

    def stock_():
        b = MeshBuilder()
        q = MeshBuilder()
        q.lathe([(.006, 0), (.0072, .01), (.0072, .30), (.004, .385), (.0055, .392), (.0055, .402), (.002, .406)], 0, 0, "kiefer", 8)
        b.add(q, T3(-.2, 0, .0072, ry=90))
        return b
    me = piece("trommelstock", stock_, 0)
    lose(o, me, -.30, .60, .705, .5, .1)
    lose(o, me, -.34, .66, .705, .35, .1)


def gitarre(art="akustik", m="kiefer", rand="eiche_dunkel"):
    """Gitarre, Hals nach oben, Decke nach -y, Rücken bei y = 0, unteres Ende im Ursprung. Länge 1,0 m."""
    b = MeshBuilder()
    if art == "akustik":
        halb = [(0, 0), (.09, .008), (.165, .05), (.192, .12), (.178, .20), (.130, .275), (.124, .32), (.142, .39), (.135, .44), (.085, .485), (0, .495)]
        r = [(p.x, p.y) for p in ki.smooth([(x, y, 0) for x, y in halb], 4)]
        um = r + [(-x, y) for x, y in r[-2:0:-1]]
        d = .098
    else:
        re = [(0, 0), (.10, .010), (.160, .07), (.155, .15), (.112, .215), (.118, .27), (.150, .33), (.150, .385), (.118, .375), (.080, .335), (.045, .335)]
        li = [(-.045, .335), (-.075, .355), (-.105, .42), (-.140, .445), (-.150, .40), (-.125, .31), (-.112, .24), (-.150, .15), (-.158, .07), (-.10, .010)]
        g = [(p.x, p.y) for p in ki.smooth([(x, y, 0) for x, y in re], 4)] + [(p.x, p.y) for p in ki.smooth([(x, y, 0) for x, y in li] + [(0, 0, 0)], 4)][:-1]
        um, d = g, .042
    b.prism(um, [], 0, d, front(), m if art != "akustik" else rand)
    if art == "akustik":
        b.prism(versatz(um, .004), [], d, d + .0015, front(), m)
        for r0, r1, mm, e_ in ((0, .048, "lack_schwarz", .0022), (.050, .056, "eiche_dunkel", .0024), (.058, .060, "papier", .0023)):
            reif(b, [(max(r0, .0005), 0), (r1, 0), (r1, .0008), (max(r0, .0005), .0008)], mm, 0, -d - e_, .335, 90)
        b.box(-.075, -d - .012, .150, .075, -d - .001, .172, "eiche_dunkel")
        hals0, breit = .39, .024
    else:
        b.prism([(.0, .09), (.10, .10), (.118, .16), (.080, .22), (.075, .32), (.028, .33), (.028, .13)], [], d, d + .002, front(), "papier")
        for z in (.135, .195, .275):
            b.box(-.042, -d - .010, z, .042, -d - .001, z + .017, "lack_schwarz")
            for i in range(6):
                scheibe(b, .0028, .002, "edelstahl", -.0325 + i * .013, -d - .010, z + .0085, 90, n=6)
        b.box(-.04, -d - .012, .085, .04, -d, .115, "edelstahl")
        for x, z in ((.085, .065), (.108, .095), (.060, .040)):
            scheibe(b, .012, .014, "papier", x, -d - .001, z, 90, n=14)
        hals0, breit = .335, .022
    ho = d + .006
    b.prism([(-breit, hals0), (breit, hals0), (breit * .84, .855), (-breit * .84, .855)], [], d - .016, ho, front(), "eiche_dunkel")
    for i in range(19):
        z = .855 - (.855 - .165) * (1 - 2 ** (-(i + 1) / 12))
        if z > hals0 + .005:
            b.box(-breit * .95, -ho - .0012, z, breit * .95, -ho, z + .0018, "edelstahl")
            if i in (2, 4, 6, 8, 11, 14):
                scheibe(b, .0035, .0006, "papier", 0, -ho - .0008, z + .014, 90, n=8)
    b.prism([(-.022, .853), (.022, .853), (.036, .885), (.034, 1.0), (0, .992), (-.034, 1.0), (-.036, .885)], [], d - .014, d + .001, front(), rand)
    for s in (-1, 1):
        for i in range(3):
            z = .895 + i * .036
            b.tube([(s * .022, -d - .001, z), (s * .022, -d - .014, z)], .0028, "edelstahl", 6)
            b.tube([(s * .034, -d + .007, z), (s * .048, -d + .007, z)], .002, "edelstahl", 5)
            b.box(s * .053 - .006, -d + .002, z - .008, s * .053 + .006, -d + .012, z + .008, "messing" if art == "akustik" else "edelstahl")
    for i in range(6):
        x = -.0325 + i * .013
        b.tube([(x, -ho - .008, .160 if art == "akustik" else .10), (x * .55, -ho - .003, .86), (x * .60, -d - .010, .895 + (i % 3) * .034)], .0007 if i > 2 else .0011, "messing" if i < 3 else "edelstahl", 4)
    return b


def gitarre_wand(o, art, m, rand, x, z):
    """Gitarre am Wandhalter, z = Unterkante."""
    o.fix(piece(f"gitarre_{art}_{m}", lambda: gitarre(art, m, rand), .0008), x, -.045, z, solid=False)

    def halter():
        b = MeshBuilder()
        b.box(-.03, -.018, -.05, .03, 0, .05, "eiche_dunkel")
        for s in (-1, 1):
            b.tube([(0, -.015, 0), (s * .034, -.05, 0), (s * .036, -.15, .008)], .006, "gummi", 8)
        return b
    o.fix(piece("gitarrenhalter", halter, 0), x, 0, z + .862, solid=False)


def verstaerker(o, x=0, y=0, z=0, rot=0.0, w=.62, hh=.50, m="lack_schwarz"):
    """Gitarrenverstärker mit Stoffbespannung und Drehknöpfen."""
    def f():
        b, d = MeshBuilder(), .27
        b.box(-w / 2, -d, .012, w / 2, 0, .012 + hh, m)
        b.box(-w / 2 + .03, -d - .003, .04, w / 2 - .03, -d, hh * .76, "stoff_leinen")
        frame_rect(b, -w / 2 + .024, .034, w / 2 - .024, hh * .78, .008, -d - .007, -d, "edelstahl")
        b.box(-w / 2 + .024, -d - .004, hh * .82, w / 2 - .024, -d, hh * .98, "edelstahl")
        for i in range(8):
            scheibe(b, .013, .016, "lack_schwarz", -w / 2 + .08 + i * (w - .20) / 7, -d - .004, hh * .90, 90, n=14)
        scheibe(b, .008, .004, "leuchtrot", w / 2 - .05, -d - .004, hh * .90, 90, n=10)
        b.tube(ki.fein([(-.12, -d / 2, hh + .012), (-.11, -d / 2, hh + .035), (.11, -d / 2, hh + .035), (.12, -d / 2, hh + .012)], 3), .010, "leder", 8)
        for s in (-1, 1):
            for yy in (-d + .03, -.03):
                b.lathe([(.016, 0), (.016, .013)], s * (w / 2 - .04), yy, "gummi", 10)
            for zz in (.012, hh + .012):
                for yy in (-d, 0):
                    ki.ball(b, s * (w / 2 - .004), yy, zz + (.004 if zz < .1 else -.004), .012, .012, .012, "edelstahl", 8)
        return b
    o.fix(piece(f"verstaerker_{w}_{hh}_{m}", f, .003), x, y, z, rot)


def monitorbox(o, x, y, z, rot=0.0, hh=.40, staender_=0.0):
    """Studiolautsprecher, wahlweise auf Stativ."""
    w, d = hh * .62, hh * .72

    def f():
        b = MeshBuilder()
        b.box(-w / 2, -d / 2, 0, w / 2, d / 2, hh, "lack_schwarz")
        def ring(r, zz, tief):
            an(b, lambda q: q.lathe([(r, 0), (r, .006), (r * .90, .010), (r * .84, .004), (r * .34, -tief), (r * .30, -tief + .012), (.001, -tief + .020)], 0, 0, "lack_grau", 30), 0, -d / 2 - .001, zz, 90)
            reif(b, [(r, 0), (r * 1.10, 0), (r * 1.10, .004), (r, .005)], "edelstahl", 0, -d / 2 - .001, zz, 90)
        ring(w * .40, hh * .36, .0)
        ring(w * .15, hh * .78, .0)
        b.box(-w * .30, -d / 2 - .003, hh * .075, w * .30, -d / 2, hh * .115, "gummi")
        scheibe(b, .004, .003, "leuchtgruen", w * .38, -d / 2, hh * .06, 90, n=8)
        return b
    o.fix(piece(f"monitorbox_{hh}", f, .004), x, y, z + staender_, rot, solid=staender_ > 0)
    if staender_:
        def g():
            b = MeshBuilder()
            b.box(-.15, -.15, 0, .15, .15, .015, "lack_schwarz")
            b.box(-.12, -.12, staender_ - .012, .12, .12, staender_, "lack_schwarz")
            b.tube([(0, 0, .01), (0, 0, staender_ - .01)], .028, "lack_anthrazit", 14)
            return b
        o.fix(piece(f"boxenstativ_{staender_}", g, .002), x, y, z, rot)


def mischpult(o, kanaele=24):
    """Regietisch mit Mischpult, Pegelanzeigen und Bildschirm; die Starttaste spielt das Band ab. Bediener bei -y, Rückseite bei y = .45."""
    W = kanaele * .052 + .16

    def tisch_():
        b = MeshBuilder()
        for s in (-1, 1):
            b.prism([(-.42, 0), (.40, 0), (.40, .98), (.10, .98), (-.42, .74)], [], s * (W / 2 + .03) - .02, s * (W / 2 + .03) + .02, side(), "eiche_dunkel")
        b.box(-W / 2 - .01, .36, .10, W / 2 + .01, .38, .94, "eiche_dunkel")
        b.box(-W / 2 - .01, -.30, .66, W / 2 + .01, .38, .68, "eiche_dunkel")
        b.box(-W / 2 - .01, .14, .94, W / 2 + .01, .40, .965, "eiche_dunkel")
        return b
    o.fix(piece(f"regietisch_{W:.2f}", tisch_, .004))

    def pult():
        b, r = MeshBuilder(), random.Random(3)
        q = MeshBuilder()
        q.box(-W / 2, 0, -.07, W / 2, .56, 0, "lack_anthrazit")
        polster(q, -W / 2, -.05, -.075, W / 2, .01, -.005, .02, "leder")
        for i in range(kanaele):
            x = -W / 2 + .03 + i * .052 + (.05 if i >= kanaele // 2 else 0) + .026
            q.box(x - .0245, .02, .0, x + .0245, .54, .0015, ("k_grau", "lack_grau")[i % 2] if i % 8 else "k_nacht")
            for j in range(8):
                y = .25 + j * .035
                m = ("lack_rot", "lack_blau", "lack_blau", "k_salbei", "k_salbei", "lack_gelb", "lack_weiss", "lack_weiss")[j]
                q.lathe([(.0088, .0015), (.0075, .013), (.0068, .0145), (.0005, .0147)], x + (.007 if j % 2 else -.007), y, m, 9)
            q.box(x - .0015, .045, .0016, x + .0015, .19, .0022, "lack_schwarz")
            fy = .06 + r.random() * .10
            q.prism([(fy - .012, .002), (fy + .012, .002), (fy + .010, .014), (fy, .010), (fy - .010, .014)], [], x - .007, x + .007, side(), "lack_weiss" if i % 8 else "lack_rot")
            for k, m in ((0, "lack_rot"), (1, "leuchtgruen" if r.random() > .5 else "lack_gelb")):
                q.box(x + .008, .200 + k * .018, .0015, x + .020, .212 + k * .018, .006, m)
        b.add(q, T3(0, -.40, .765, rx=20))
        q = MeshBuilder()                                     # Pegelbrücke
        q.box(-W / 2, 0, 0, W / 2, .05, .16, "lack_anthrazit")
        for i in range(kanaele):
            x = -W / 2 + .03 + i * .052 + (.05 if i >= kanaele // 2 else 0) + .026
            h_ = r.randint(4, 9)
            for k in range(12):
                m = ("leuchtgruen" if k < 8 else "leuchtschrift") if k < h_ else "k_grau"
                q.box(x - .012, -.002, .018 + k * .011, x + .012, 0, .026 + k * .011, m)
        b.add(q, T3(0, .135, .945, rx=-12))
        return b
    o.fix(piece(f"mischpult_{kanaele}", pult, 0))
    rechner(o, 0, .30, .965, 0, .56, False) if False else None

    def taste():
        b = MeshBuilder()
        b.box(-.018, -.014, 0, .018, .014, .010, "leuchtschrift")
        return b
    n = o.move(piece("starttaste", taste, .002), 0, -.17, .858, ("kipp", 6))
    o.geraet("klang", n, 0, .3, 1.2, datei="radio")


def schaumstoff(o, x, z, nx=2, nz=3, a=.50, farben=("k_grau", "k_ziegel")):
    """Akustikplatten mit Keilprofil, im Schachbrett gedreht."""
    def f(m, quer):
        b, n = MeshBuilder(), 9
        p = [(-a / 2, 0), (a / 2, 0)]
        for i in range(n, 0, -1):
            p += [(-a / 2 + i * a / n, .016), (-a / 2 + (i - .5) * a / n, .052)]
        p += [(-a / 2, .016)]
        q = MeshBuilder()
        q.prism(p, [], -a / 2, a / 2, lambda u, v, d: (u, -v, d), m)
        b.add(q, T3(ry=90 if quer else 0))
        return b
    for i in range(nx):
        for j in range(nz):
            m = farben[(i + j) % 2]
            o.fix(piece(f"schaum_{m}_{(i + j) % 2}_{a}", lambda: f(m, (i + j) % 2), 0), x + (i - (nx - 1) / 2) * a, 0, z + (j - (nz - 1) / 2) * a, solid=False)


def keyboard(o, x=0, y=0, rot=0.0):
    """Synthesizer auf Scherenständer; Klaviatur spielt."""
    q = o.neu(x, y, 0, rot)

    def f():
        b, W = MeshBuilder(), .96
        for s in (-1, 1):
            for t in (-1, 1):
                b.tube([(-t * .30, s * .13, .03), (t * .30, s * .13, .80)], .014, "lack_schwarz", 8)
            b.tube([(s * .30, -.20, .018), (s * .30, .20, .018)], .014, "lack_schwarz", 8)
            b.tube([(s * .30, -.18, .81), (s * .30, .18, .81)], .013, "lack_schwarz", 8)
        b.prism([(-.17, .825), (.17, .825), (.17, .93), (.05, .905), (-.02, .865), (-.17, .860)], [], -W / 2, W / 2, side(), "lack_anthrazit")
        for s in (-1, 1):
            b.prism([(-.18, .82), (.18, .82), (.18, .945), (.05, .918), (-.03, .885), (-.18, .885)], [], s * W / 2 - .012, s * W / 2 + .012, side(), "eiche_dunkel")
        r = random.Random(2)
        for i in range(18):
            for j in range(2):
                if 7 <= i <= 10:
                    continue
                an(b, lambda c: c.lathe([(.011, 0), (.009, .014), (.0005, .015)], 0, 0, ("lack_weiss", "lack_orange", "lack_weiss")[(i + j) % 3], 10), -.43 + i * .0505, .080 + j * .05, .911 + j * .0104, rx=11.8)
        an(b, lambda c: c.box(-.09, -.025, 0, .09, .025, .002, "leuchtgruen"), 0, .105, .9165, rx=11.8)
        return b

    def t_():
        b = MeshBuilder()
        tasten(b, -.423, -.145, .010, 36)
        return b
    q.fix(piece("synthesizer", f, .001))
    n = q.move(piece("synthtasten", t_, 0), 0, -.022, .880, ("kipp", 1))
    q.geraet("klang", n, 0, 0, .9, datei="klavier")


def mikrofon(o, x=0, y=0, rot=0.0, hh=1.52):
    """Mikrofonstativ mit Galgen und Großmembranmikrofon."""
    def f():
        b = MeshBuilder()
        b.lathe([(.14, 0), (.14, .012), (.10, .022), (.016, .026), (.012, hh * .62)], 0, 0, "lack_schwarz", 24)
        b.tube([(0, 0, hh * .6), (0, 0, hh)], .008, "edelstahl", 8)
        b.lathe([(.018, hh - .03), (.018, hh + .02)], 0, 0, "lack_schwarz", 12)
        b.tube([(0, .20, hh - .06), (0, -.42, hh + .12)], .007, "edelstahl", 8)
        b.lathe([(.026, hh - .10), (.026, hh - .03)], 0, .205, "lack_schwarz", 14)
        z = hh - .10
        b.tube([(0, -.42, hh + .12), (0, -.42, z + .17)], .006, "lack_schwarz", 6)
        b.lathe([(.020, z), (.025, z + .01), (.025, z + .09), (.027, z + .095), (.027, z + .15), (.020, z + .17), (.001, z + .174)], 0, -.42, "edelstahl", 20)
        for zz in (z + .02, z + .10, z + .15):
            b.tube([(.046 * math.cos(TAU * k / 16), -.42 + .046 * math.sin(TAU * k / 16), zz) for k in range(17)], .003, "lack_schwarz", 5)
        an(b, lambda q: q.lathe([(.066, 0), (.070, .003), (.066, .006), (.001, .003)], 0, 0, "k_grau", 24), 0, -.52, z + .10, 90)
        b.tube(ki.fein([(0, -.42, z), (.03, -.36, z - .20), (.02, -.10, z - .10), (.02, -.02, .7), (.06, .05, .02), (.30, .10, .006)], 5), .0035, "gummi", 6)
        return b
    o.fix(piece(f"mikrofon_{hh}", f, 0), x, y, 0, rot)


def platten_reihe(o, w, x=0, y=0, z=0, seed=0):
    """Schallplatten, stehend, mit bunten Rücken."""
    def f():
        b, r, a = MeshBuilder(), random.Random(seed), 0
        while a < w - .006:
            t_ = r.choice((.0035, .0035, .005, .007))
            b.box(a, -.315 - r.uniform(-.003, .006), 0, a + t_ - .0004, 0, .315, r.choice(("lack_schwarz", "k_ziegel", "k_senf", "k_nacht", "papier", "lack_wein", "k_salbei", "lack_taube", "k_creme", "lack_orange")))
            a += t_
        return b
    o.fix(piece(f"lps_{w:.2f}_{seed}", f, 0), x, y, z, solid=False)


def plattenspieler(o, x=0, y=0, z=0):
    """Plattenspieler mit offener Haube; E am Tonarm spielt."""
    q = o.neu(x, y, z)

    def f():
        b = MeshBuilder()
        b.box(-.22, -.36, .012, .22, 0, .095, "eiche_dunkel")
        b.box(-.215, -.355, .095, .215, -.005, .098, "lack_schwarz")
        b.lathe([(.150, .098), (.152, .102), (.152, .116), (.150, .118)], -.045, -.18, "edelstahl", 40)
        b.lathe([(.148, .1182), (.148, .1202), (.050, .1204)], -.045, -.18, "lack_schwarz", 40)
        b.lathe([(.050, .1204), (.050, .1210), (.004, .1212), (.004, .130), (.001, .131)], -.045, -.18, "lack_orange", 24)
        b.lathe([(.030, .098), (.030, .118), (.012, .122), (.012, .140)], .160, -.065, "edelstahl", 20)
        scheibe(b, .012, .010, "edelstahl", .170, -.31, .098)
        for sx in (-1, 1):
            for yy in (-.32, -.04):
                b.lathe([(.022, 0), (.024, .013)], sx * .18, yy, "gummi", 14)
        an(b, lambda c: (c.box(-.22, -.36, .10, .22, 0, .104, "aquariumglas"), c.box(-.22, -.36, .02, .22, -.356, .10, "aquariumglas"), c.box(-.22, -.356, .02, -.216, 0, .10, "aquariumglas"), c.box(.216, -.356, .02, .22, 0, .10, "aquariumglas")), 0, -.005, .098, rx=-68)
        return b

    def arm():
        b = MeshBuilder()
        b.tube(ki.fein([(0, .035, 0), (0, -.06, 0), (-.012, -.16, -.004), (-.034, -.205, -.010)], 4), .004, "edelstahl", 8)
        b.lathe([(.013, -.012), (.013, .012)], 0, .040, "edelstahl", 12)
        b.box(-.046, -.232, -.018, -.028, -.200, -.006, "lack_schwarz")
        return b
    q.fix(piece("plattenspieler", f, 0), solid=False)
    n = q.move(piece("tonarm", arm, 0), .160, -.065, .142, ("dreh", -24))
    q.geraet("klang", n, 0, -.2, .2, datei="radio")


def plattenmoebel(o, w=1.30):
    """Niedriges Regal für Schallplatten."""
    n = 3

    def f():
        b, d, hh, a = MeshBuilder(), .38, .78, .024
        for i in range(n + 1):
            x = -w / 2 + i * (w - a) / n
            b.box(x, -d, .06, x + a, 0, hh, "eiche")
        for z in (.06, .407, hh - a):
            b.box(-w / 2 + .001, -d + .001, z, w / 2 - .001, 0, z + a, "eiche")
        b.box(-w / 2 + a, -.012, .08, w / 2 - a, 0, hh - .02, "eiche")
        b.box(-w / 2 + .05, -d + .05, 0, w / 2 - .05, -.05, .06, "lack_schwarz")
        return b
    o.fix(piece(f"plattenmoebel_{w}", f, .002))
    p = (w - .024) / n
    for j, z in enumerate((.085, .432)):
        for i in range(n):
            platten_reihe(o, p - .05 - (.06 if (i + j) % 3 == 1 else 0), -w / 2 + .026 + i * p, -.03, z, i + j * n)


# ==== Wohnen und Gastronomie ==================================================================================
def sofa(o, l=2.2, m="stoff_ziegel", ecke=0, tief=.95, kissen=("stoff_senf", "stoff_weiss"), fuss="eiche_dunkel"):
    """Modernes Sofa, Rückseite y = 0, Front -y. ecke = 1 (Chaiselongue rechts), -1 (links), 0 keine."""
    ch = 1.62

    def f():
        b, arm, sz = MeshBuilder(), .17, .43
        n = max(2, round((l - 2 * arm) / .80))
        w = (l - 2 * arm) / n
        polster(b, -l / 2 + .01, -tief + .02, .13, l / 2 - .01, -.01, .27, .03, m)
        polster(b, -l / 2, -.24, .13, l / 2, 0, .74, .055, m)
        for s in (-1, 1):
            if s == ecke:
                polster(b, s * l / 2 - (arm if s > 0 else 0), -tief, .13, s * l / 2 + (arm if s < 0 else 0), 0, .60, .05, m)
            else:
                polster(b, s * l / 2 - (arm if s > 0 else 0), -tief, .13, s * l / 2 + (arm if s < 0 else 0), 0, .60, .05, m)
        for i in range(n):
            x = -l / 2 + arm + i * w
            lang = ecke and i == (n - 1 if ecke > 0 else 0)
            polster(b, x + .004, -(ch if lang else tief + .01), .27, x + w - .004, -.22, sz + .02, .045, m, .018)
            if lang:
                polster(b, x + .004, -ch + .01, .13, x + w - .004, -tief + .04, .27, .03, m)
            an(b, lambda q: polster(q, -w / 2 + .01, -.09, -.23, w / 2 - .01, .09, .23, .075, m, .0), x + w / 2, -.29, sz + .235, rx=-10)
        for s, (x, r) in enumerate(((-l / 2 + arm + .22, 12), (l / 2 - arm - .22, -14))):
            an(b, lambda q: mo.pillow(q, 0, 0, 0, .46, .46, .15, kissen[s % len(kissen)], 0, 0, s * 4), x, -.44, sz + .235, rx=72, rz=r)
        ecken = [(sx * (l / 2 - .07), y) for sx in (-1, 1) for y in (-tief + .07, -.07)]
        if ecke:
            i = n - 1 if ecke > 0 else 0
            x = -l / 2 + arm + i * w
            ecken += [(x + .08, -ch + .08), (x + w - .08, -ch + .08)]
        for x, y in ecken:
            b.lathe([(.014, 0), (.022, .125), (.022, .14)], x, y, fuss, 12)
        return b
    o.fix(piece(f"sofa_{l}_{m}_{ecke}_{tief}_{kissen[0]}", f, 0))


def klubsessel(o, x=0, y=0, rot=0.0, m="leder", sitze=1):
    """Chesterfield-Sessel oder -Sofa mit gerollten Armlehnen, Knopfheftung und Messingnägeln. Mitte, Front -y."""
    w = .52 + .60 * sitze

    def f():
        b, d = MeshBuilder(), .84
        X, Y = w / 2, d / 2
        polster(b, -X + .06, -Y + .04, .10, X - .06, Y - .05, .30, .03, m)
        iw = (w - .44) / sitze
        for i in range(sitze):
            a = -X + .22 + i * iw
            polster(b, a + .003, -Y - .01, .29, a + iw - .003, Y - .22, .45, .05, m, .020)
        for s in (-1, 1):                                     # Armlehnen
            polster(b, s * (X - .12) - .095, -Y + .015, .10, s * (X - .12) + .095, Y - .06, .60, .04, m)
            an(b, lambda q: q.lathe([(.002, 0), (.055, .001), (.092, .012), (.104, .03), (.104, d - .16), (.09, d - .12), (.05, d - .10)], 0, 0, m, 24), s * (X - .115), -Y - .01, .615, -90)
            scheibe(b, .050, .010, m, s * (X - .115), -Y - .008, .615, 90, n=20)
            for k in range(14):
                a = TAU * k / 14
                ki.ball(b, s * (X - .115) + .072 * math.cos(a), -Y - .008, .615 + .072 * math.sin(a), .0055, .004, .0055, "messing", 6)
            for k in range(11):
                ki.ball(b, s * (X - .115), -Y + .012, .14 + k * .036, .0055, .004, .0055, "messing", 6)
        def ruecken(u, v):                                    # Rücken mit Knopfheftung
            x = -X + .10 + u * (w - .20)
            nx, nz = (x / .125), (v * 4.2)
            tuft = abs(math.sin(math.pi * (nx + nz) / 2) * math.sin(math.pi * (nx - nz) / 2)) ** .55
            z = .40 + v * .37
            y = Y - .20 + .06 * v - .045 * tuft
            return x, y, z
        mo.cloth(b, ruecken, 44 * sitze, 20, m)
        an(b, lambda q: q.lathe([(.05, 0), (.092, .010), (.104, .03), (.104, w - .23), (.092, w - .21), (.05, w - .20)], 0, 0, m, 24), -X + .10, Y - .085, .755, ry=90)
        polster(b, -X + .08, Y - .16, .10, X - .08, Y - .01, .76, .04, m)
        for sx in (-1, 1):
            for yy in (-Y + .09, Y - .10):
                b.lathe([(.020, 0), (.030, .02), (.034, .05), (.026, .08), (.030, .11)], sx * (X - .11), yy, "eiche_dunkel", 14)
        return b
    o.fix(piece(f"klubsessel_{m}_{sitze}", f, 0), x, y, 0, rot)


def kamin(o, m="marmor", w=1.45, hh=1.12):
    """Kamin mit Holzscheiten, Glut auf E."""
    def f():
        b, d = MeshBuilder(), .26
        b.box(-w / 2 - .06, -.62, 0, w / 2 + .06, 0, .045, "marmor_dunkel" if m == "marmor" else "granit")
        for s in (-1, 1):
            b.box(s * w / 2 - (.24 if s > 0 else 0), -d, .045, s * w / 2 + (.24 if s < 0 else 0), 0, hh - .14, m)
            b.sweep(rect(s * (w / 2 - .12) - .075, .16, s * (w / 2 - .12) + .075, hh - .26), [(0, -.004), (0, .014), (.018, .018), (.030, -.002)], front(-d), m, closed=True)
            b.box(s * (w / 2 - .12) - .135, -d - .02, .045, s * (w / 2 - .12) + .135, 0, .13, m)
        b.box(-w / 2 + .24, -d, hh - .32, w / 2 - .24, 0, hh - .14, m)
        reif(b, [(.030, 0), (.062, 0), (.050, .016), (.036, .016)], m, 0, -d, hh - .23, 90, n=24)
        b.sweep([(w / 2, -.0), (w / 2, -d), (-w / 2, -d), (-w / 2, 0)], [(0, hh - .14), (-.02, hh - .14), (-.05, hh - .07), (-.09, hh - .045), (0, hh - .045)], plan(), m)
        b.box(-w / 2 - .10, -d - .10, hh - .045, w / 2 + .10, 0, hh, m)
        b.box(-w / 2 + .24, -.03, .045, w / 2 - .24, -.01, hh - .32, "lack_schwarz")
        for s in (-1, 1):
            b.prism([(-.24, .045), (-.03, .045), (-.03, hh - .32), (-.24, hh - .32)], [], s * (w / 2 - .245) - .004, s * (w / 2 - .245) + .004, side(), "schmiedeeisen")
        for x in (-.22, .22):                                 # Böcke
            b.tube([(x, -.30, .05), (x, -.27, .12), (x, -.05, .12)], .010, "schmiedeeisen", 8)
            b.tube([(x, -.29, .11), (x, -.29, .25)], .010, "schmiedeeisen", 8)
            ki.ball(b, x, -.29, .265, .020, .020, .020, "messing", 12)
        return b
    o.fix(piece(f"kamin_{m}_{w}", f, .002))

    def scheite():
        b, r = MeshBuilder(), random.Random(3)
        for i, (y, z, a) in enumerate(((-.20, .160, 3), (-.11, .165, -4), (-.155, .235, 6))):
            def s_(q):
                n = 11
                k = [r.uniform(.85, 1.1) for _ in range(n)]
                rg = [[(x, .040 * k[j] * math.cos(TAU * j / n), .040 * k[j] * math.sin(TAU * j / n)) for j in range(n)] for x in (-.28, -.10, .10, .28)]
                loft(q, rg, "fachwerk")
            an(b, s_, 0, y, z, rz=a)
        return b

    def glut():
        b, r = MeshBuilder(), random.Random(4)
        for i in range(26):
            ki.ball(b, r.uniform(-.24, .24), r.uniform(-.24, -.07), .062 + r.uniform(0, .03), r.uniform(.015, .03), r.uniform(.015, .025), r.uniform(.010, .02), "fachwerk", 7, .4, i)
        return b
    o.fix(piece("scheite", scheite, 0), solid=False)
    n = o.move(piece("glutbett", glut, 0), 0, 0, 0, ("kipp", 1))
    o.geraet("leuchten", n, 0, -.15, .15, netz="glutbett", mat="leuchtschrift")


def pfanne(b, x, y, z, r, m="messing", haengt=True):
    """Stielpfanne, am Stiel hängend."""
    def f(q):
        q.lathe([(r * .80, 0), (r, .045), (r + .004, .047), (r - .003, .047), (r * .79, .004), (.001, .0038)], 0, 0, m, 26)
        q.tube(ki.fein([(r - .004, 0, .034), (r + .06, 0, .050), (r + .20, 0, .060)], 4), .007, "schmiedeeisen", 8)
        q.tube([(r + .20 + .013 * math.cos(TAU * k / 10), 0, .060 + .013 * math.sin(TAU * k / 10)) for k in range(11)], .004, "schmiedeeisen", 6)
    an(b, f, x, y, z - r - .21, 0, 90 if False else -90, 0) if haengt else an(b, f, x, y, z)


def topfhimmel(o, l=1.9, w=.62, zd=1.0):
    """Hängende Topfstange über der Kücheninsel. Ursprung an der Decke, zd = Abhängung."""
    def f():
        b = MeshBuilder()
        p = ki.rrect(-l / 2, -w / 2, l / 2, w / 2, .10, 5)
        b.tube([(q[0], q[1], -zd) for q in p + p[:1]], .014, "messing", 10)
        for i in range(1, 6):
            x = -l / 2 + i * l / 6
            b.tube([(x, -w / 2, -zd), (x, w / 2, -zd)], .007, "messing", 8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.tube([(sx * l * .36, sy * w * .5, -zd), (sx * l * .30, sy * w * .28, 0)], .004, "messing", 6)
            for sy in (-1, 1):
                scheibe(b, .03, .012, "messing", sx * l * .30, sy * w * .28, -.012)
        r = random.Random(2)
        for i in range(12):
            s = 1 if i % 2 else -1
            x = -l / 2 + .16 + (i // 2) * (l - .32) / 5
            y = s * w / 2
            b.tube(ki.fein([(x, y, -zd + .018), (x, y + .014 * s, -zd), (x, y, -zd - .03), (x, y, -zd - .055), (x, y + .012, -zd - .068), (x, y + .018, -zd - .055)], 3), .003, "schmiedeeisen", 6)
            q_ = (.14, .10, .12, .085, .13, .095)[(i // 2 + (i % 2) * 2) % 6]
            if i % 5 == 3:                                    # Schöpfkelle
                b.tube([(x, y + .010, -zd - .05), (x, y + .010, -zd - .33)], .004, "edelstahl", 6)
                ki.ball(b, x, y - .01, -zd - .35, .045, .040, .030, "edelstahl", 14)
            else:
                an(b, lambda q: pfanne(q, 0, 0, 0, q_), x, y + .008, -zd - .045, rz=90 + r.uniform(-12, 12))
        for x, rr, hh in ((-.50, .13, .14), (.0, .15, .17), (.50, .12, .12)):
            topf(b, x, 0, -zd + .008, rr, hh)
            b.lathe([(rr, -zd + hh + .010), (rr * .7, -zd + hh + .022), (.012, -zd + hh + .026), (.012, -zd + hh + .045), (.018, -zd + hh + .052), (.002, -zd + hh + .056)], x, 0, "messing", 24)
        return b
    o.fix(piece(f"topfhimmel_{l}_{w}_{zd}", f, 0), solid=False)


def profiherd(o, w=1.20, m="lack_schwarz"):
    """Großer Gasherd mit sechs Brennern, zwei Backöfen und Messinggriffen. Mitte, Rückseite y = 0."""
    d = .66

    def f():
        b = MeshBuilder()
        b.box(-w / 2, -d + .03, .12, w / 2, 0, .16, m)
        b.box(-w / 2, -d + .03, .16, -w / 2 + .03, 0, .88, m)
        b.box(w / 2 - .03, -d + .03, .16, w / 2, 0, .88, m)
        b.box(-.02, -d + .03, .16, .02, 0, .74, m)
        b.box(-w / 2 + .03, -.03, .16, w / 2 - .03, 0, .88, "lack_anthrazit")
        b.box(-w / 2, -d + .03, .74, w / 2, -.03, .88, m)
        b.box(-w / 2 - .005, -d - .01, .885, w / 2 + .005, 0, .905, "edelstahl")
        b.box(-w / 2, -d, .76, w / 2, -d + .03, .885, m)
        b.box(-w / 2, -.03, .905, w / 2, 0, .99, "edelstahl")
        b.tube([(-w / 2 + .03, -d - .055, .860), (w / 2 - .03, -d - .055, .860)], .012, "messing", 12)
        for s in (-1, 0, 1):
            b.tube([(s * (w / 2 - .06), -d - .055, .86), (s * (w / 2 - .06), -d + .01, .86)], .009, "messing", 8)
        for i in range(8):
            x = -w / 2 + .09 + i * (w - .18) / 7
            scheibe(b, .022, .024, "messing", x, -d, .805, 90, n=20)
            b.box(x - .002, -d - .026, .805, x + .002, -d - .023, .826, "lack_schwarz")
        for sx in (-1, 1):
            for y in (-d + .08, -.06):
                b.lathe([(.022, 0), (.018, .02), (.018, .12)], sx * (w / 2 - .06), y, "messing", 14)
            for z in (.34, .52):
                for i in range(8):
                    b.tube([(sx * .31 - .25, -d + .08 + i * .07, z), (sx * .31 + .25, -d + .08 + i * .07, z)], .003, "edelstahl", 5)
        for i in range(3):
            x = (i - 1) * w / 3
            for y in (-.48, -.20):
                b.lathe([(.055, .905), (.055, .915), (.040, .922), (.040, .930), (.030, .934), (.001, .935)], x, y, "schmiedeeisen", 22)
                b.lathe([(.020, .934), (.018, .938), (.001, .939)], x, y, "messing", 16)
            a, c = x - w / 6 + .012, x + w / 6 - .012
            for q in ((a, -.62, c, -.605), (a, -.075, c, -.06), (a, -.605, a + .015, -.075), (c - .015, -.605, c, -.075), (a + .015, -.347, c - .015, -.333)):
                b.box(q[0], q[1], .925, q[2], q[3], .945, "schmiedeeisen")
            for y in (-.48, -.20):
                for k in range(4):
                    an(b, lambda q: q.box(.028, -.005, 0, .118, .005, .015, "schmiedeeisen"), x, y, .932, rz=45 + 90 * k)
        return b

    def tuer():
        b = MeshBuilder()
        frame_rect(b, -.27, 0, .27, .55, .075, -.032, 0, m)
        b.box(-.20, -.022, .07, .20, -.012, .48, "aquariumglas")
        b.tube([(-.22, -.03, .505), (-.22, -.075, .505), (.22, -.075, .505), (.22, -.03, .505)], .011, "messing", 10)
        reif(b, [(.030, 0), (.034, 0), (.034, .004), (.030, .004)], "messing", 0, -.032, .040, 90, n=20)
        return b
    o.fix(piece(f"profiherd_{w}_{m}", f, .0015))
    for s in (-1, 1):
        o.move(piece(f"profiofen_{m}", tuer, .002), s * .30, -d + .028, .175, ("kipp", 82))
    for x, y in ((-w / 3, -.48), (0, -.20), (w / 3, -.48)):
        o.geraet("herd", None, x, y, .951, r=.046)


def messerleiste(o, x, z):
    def f():
        b = MeshBuilder()
        b.box(-.26, -.016, -.022, .26, 0, .022, "eiche_dunkel")
        for i, l in enumerate((.24, .21, .18, .15, .13, .20)):
            a = -.21 + i * .083
            b.prism([(a - .004, -.13 + .11), (a + .022, .02 - .0), (a + .022, .02 - l), (a + .006, .02 - l + .03), (a - .004, .02 - l * .6)][::1] if False else [(a, .025), (a + .026, .025), (a + .026, .06 - l), (a + .004, .045 - l * .55)], [], .017, .0195, front(), "edelstahl")
            b.box(a + .003, -.027, .025, a + .024, -.010, .125, "lack_schwarz")
            for zz in (.05, .09):
                scheibe(b, .003, .001, "messing", a + .0135, -.027, zz, 90, n=8)
        return b
    o.fix(piece("messerleiste", f, .0005), x, 0, z, solid=False)


def weinglas():
    b = MeshBuilder()
    b.lathe([(.034, 0), (.034, .002), (.006, .006), (.0035, .012), (.0035, .085), (.012, .092), (.032, .112), (.038, .140), (.034, .180), (.032, .205), (.031, .205), (.033, .180), (.036, .140), (.031, .114), (.010, .096), (.001, .094)], 0, 0, "aquariumglas", 20)
    return b


def gedeck(o, x, y, z, rot=0.0):
    """Teller, Besteck, Serviette, greifbares Weinglas."""
    q = o.neu(x, y, z, rot)

    def f():
        b = MeshBuilder()
        b.lathe([(.070, 0), (.085, .004), (.132, .014), (.133, .017), (.085, .008), (.001, .007)], 0, 0, "porzellan", 36)
        b.lathe([(.050, .008), (.060, .010), (.098, .020), (.099, .023), (.060, .014), (.001, .013)], 0, 0, "porzellan", 32)
        polster(b, -.045, -.080, .0155, .045, .070, .0215, .0028, "stoff_leinen")
        for s, l in ((-.160, .19), (.158, .20), (.178, .18)):
            b.box(s - .004, -.09, 0, s + .004, .01, .003, "edelstahl")
            loft(b, [ellipse_ring(s, .055, .010 * k, .046, zz, 2, 12) for k, zz in ((1, 0), (.9, .003))], "edelstahl")
        return b
    q.fix(piece("gedeck", f, 0), 0, 0, .0005, solid=False)
    lose(q, piece("weinglas", weinglas, 0), .15, .165, .0005, 0, .1)


def weinregal(o, w=1.0, hh=2.0, seed=1):
    """Rautenregal mit Weinflaschen."""
    def f():
        b, r, d, t_ = MeshBuilder(), random.Random(seed), .30, .022
        for x in (-w / 2, w / 2 - t_):
            b.box(x, -d, 0, x + t_, 0, hh, "eiche_dunkel")
        for z in (.06, hh * .36, hh - t_):
            b.box(-w / 2 + t_, -d, z, w / 2 - t_, 0, z + t_, "eiche_dunkel")
        b.box(-w / 2 + t_, -.012, .08, w / 2 - t_, 0, hh, "eiche_dunkel")
        nx, nz = round((w - .04) / .105), round(hh * .60 / .105)
        for i in range(nx + 1):
            for j in range(nz):
                x = -w / 2 + .03 + i * (w - .06) / nx
                z = hh * .36 + .03 + j * .105
                if i < nx:
                    b.box(x, -d + .02, z + .085, x + (w - .06) / nx, -d + .035, z + .097, "eiche")
                    if r.random() < .8:
                        cx, cz = x + (w - .06) / nx / 2, z + .040
                        g = r.choice(("lack_laden", "lack_schwarz", "k_salbei_dunkel"))
                        k = r.choice(("lack_wein", "schriftgold", "lack_schwarz", "k_senf"))
                        an(b, lambda q: (q.lathe([(.036, .06), (.038, .07), (.038, .20), (.014, .255), (.014, .28)], 0, 0, g, 14), q.lathe([(.0145, .262), (.0155, .264), (.0155, .315), (.012, .317)], 0, 0, k, 14)), cx, -.0, cz, 90)
        return b
    o.fix(piece(f"weinregal_{w}_{hh}_{seed}", f, .001))


# ==== Billardclub =============================================================================================
def billardtisch(o, tuch="stoff_gruen", holz="eiche_dunkel"):
    """Poolbillard 2,34 × 1,17 m Spielfläche, Länge entlang x, Tuch auf z = 0,80."""
    X, Y, Z = 1.17, .585, .80
    ek = lambda sx, sy, innen: _taschenbogen(sx, sy, X, Y, innen)

    def rand(innen):
        """Umriss der Banden: innen = Tuch (Taschen ausgespart), sonst Rahmenöffnung (Taschen ausgebuchtet)."""
        p = []
        A = math.degrees(math.acos(.02 / .07))
        for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            c = (sx * (X + .03), sy * (Y + .03))
            a1, a2 = a0 - A, a0 + 90 + A
            if innen:
                a2 -= 360
            p += [(c[0] + .07 * math.cos(GRAD(a1 + (a2 - a1) * k / 12)), c[1] + .07 * math.sin(GRAD(a1 + (a2 - a1) * k / 12))) for k in range(13)]
            if a0 in (0, 180):
                c = (0, sy * (Y + .06))
                a1, a2 = a0 - 9.3, a0 + 189.3
                if innen:
                    a2 -= 360
                p += [(c[0] + .062 * math.cos(GRAD(a1 + (a2 - a1) * k / 10)), c[1] + .062 * math.sin(GRAD(a1 + (a2 - a1) * k / 10))) for k in range(11)]
        return p

    def f():
        b = MeshBuilder()
        b.prism(rand(True), [], Z - .03, Z, plan(), tuch)
        aussen = ki.rrect(-X - .175, -Y - .175, X + .175, Y + .175, .075, 6)
        b.prism(aussen, [rand(False)[::-1]], Z - .055, Z + .045, plan(), holz)
        b.prism(ki.rrect(-X - .160, -Y - .160, X + .160, Y + .160, .06, 5), [ki.rrect(-X - .02, -Y - .02, X + .02, Y + .02, .02, 3)[::-1]], Z - .070, Z - .055, plan(), "messing")
        # Banden
        seg = [((-X, -Y), (-.062, -Y)), ((.062, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (.062, Y)), ((-.062, Y), (-X, Y)), ((-X, Y), (-X, -Y))]
        for (x0, y0), (x1, y1) in seg:
            L = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            nx, ny = uy, -ux                                  # nach außen
            r = []
            for ende, q in ((0, 1), (1, -1)):
                bx, by = (x0, y0) if ende == 0 else (x1, y1)
                seite = abs(bx) < .1
                v, h_ = (.018 if seite else .075), (.004 if seite else .040)
                N = lambda s, o_, z: (bx + ux * q * s + nx * o_, by + uy * q * s + ny * o_, z)
                r.append([N(v, 0, Z + .026), N(v, 0, Z + .036), N(h_, .052, Z + .046), N(h_, .052, Z - .002), N(v, .012, Z - .002)])
            for k in range(5):
                b.face([r[0][k], r[1][k], r[1][(k + 1) % 5], r[0][(k + 1) % 5]], tuch)
            b.face(r[0][::-1], tuch)
            b.face(r[1], tuch)
        # Taschen
        for x, y, q in [(sx * (X + .03), sy * (Y + .03), .070) for sx in (-1, 1) for sy in (-1, 1)] + [(0, sy * (Y + .06), .062) for sy in (-1, 1)]:
            m = MeshBuilder()
            m.lathe([(q + .001, Z + .046), (q - .004, Z + .040), (q - .006, Z - .02), (q * .85, Z - .10), (q * .5, Z - .13), (.001, Z - .135)], 0, 0, "lack_schwarz", 22)
            del m.f[-2:], m.m[-2:], m.s[-2:]
            m.sheets = set()
            b.add(m, T3(x, y, 0))
            reif(b, [(q - .006, Z + .040), (q + .010, Z + .0455), (q + .010, Z + .049), (q - .002, Z + .049)], "messing", x, y, 0, n=26)
        for i in range(1, 8):                                 # Perlmuttpunkte
            if i != 4:
                for s in (-1, 1):
                    scheibe(b, .006, .001, "porzellan", -X + i * X / 4, s * (Y + .115), Z + .0445, n=8)
        for i in range(1, 4):
            for s in (-1, 1):
                scheibe(b, .006, .001, "porzellan", s * (X + .115), -Y + i * Y / 2, Z + .0445, n=8)
        # Korpus mit Füllungen, gedrechselte Beine
        kx, ky = X + .10, Y + .10
        b.box(-kx, -ky, .46, kx, ky, Z - .07, holz)
        for a, L, t_, n in ((0, kx, ky, 3), (180, kx, ky, 3), (90, ky, kx, 2), (270, ky, kx, 2)):
            q = MeshBuilder()
            for i in range(n):
                p = 2 * L / n
                q.sweep(rect(-L + i * p + .06, .50, -L + (i + 1) * p - .06, Z - .11), [(0, -.004), (0, .012), (.016, .016), (.030, -.004)], front(-t_), holz, closed=True)
            q.box(-L - .012, -t_ - .012, .455, L + .012, -t_, .475, holz)
            b.add(q, T3(rz=a))
        for x in (-X + .02, X - .02):
            for y in (-Y + .02, Y - .02):
                b.box(x - .075, y - .075, .36, x + .075, y + .075, .47, holz)
                b.lathe([(.045, 0), (.060, .015), (.060, .045), (.035, .065), (.048, .085), (.040, .10), (.058, .20), (.074, .28), (.060, .32), (.066, .335), (.066, .365)], x, y, holz, 22)
        return b
    o.fix(piece(f"billardtisch_{tuch}", f, 0))


def _taschenbogen(*a):
    return None


KUGELN = ("lack_gelb", "lack_blau", "lack_rot", "k_nacht", "lack_orange", "lack_gruen", "lack_wein", "lack_schwarz")


def kugel(n):
    """Billardkugel mit kleiner Standfläche, damit sie auf dem Tuch liegen bleibt. n = 0 Weiße, 9 bis 15 gestreift."""
    r = .0286
    b = MeshBuilder()
    m = "porzellan" if n == 0 else KUGELN[(n - 1) % 8]
    rg = []
    K = 14
    for j in range(K + 1):
        a = -HALF + math.pi * j / K
        a = max(-1.13, min(1.27, a)) if j in (0, K) else max(-1.05, a * .96)
        rg.append((r * math.cos(a), r * math.sin(a)))
    for i, (p, q) in enumerate(zip(rg, rg[1:])):
        h_ = abs(p[1] + q[1]) / 2 / r
        mm = m if n < 9 or h_ < .52 else "porzellan"
        for k in range(20):
            c = lambda e, kk: (e[0] * math.cos(TAU * kk / 20), e[0] * math.sin(TAU * kk / 20), e[1] - rg[0][1])
            b.face([c(p, k), c(p, k + 1), c(q, k + 1), c(q, k)], mm, True)
    b.face([(rg[0][0] * math.cos(TAU * k / 20), rg[0][0] * math.sin(TAU * k / 20), 0) for k in range(20)][::-1], "porzellan" if n > 8 else m)
    b.face([(rg[-1][0] * math.cos(TAU * k / 20), rg[-1][0] * math.sin(TAU * k / 20), rg[-1][1] - rg[0][1]) for k in range(20)], "porzellan" if n else m)
    if n:
        for s in (-1, 1):
            scheibe(b, .0105, .0012, "porzellan", 0, s * (r - .0010) + (.0006 if s < 0 else -.0002) * 0, -rg[0][1], 90 if s < 0 else -90, n=14, fase=.0004)
            b.box(-.0012, s * (r + .0004) - .0002, -rg[0][1] - .005, .0012, s * (r + .0004) + .0002, -rg[0][1] + .005, "lack_schwarz")
    return b


def queue_(liegend=True):
    """Billardqueue, 1,45 m, entlang x."""
    b, q = MeshBuilder(), MeshBuilder()
    q.lathe([(.0145, 0), (.0150, .01), (.0140, .32)], 0, 0, "lack_schwarz", 10)
    q.lathe([(.0141, .32), (.0141, .335)], 0, 0, "messing", 10)
    q.lathe([(.0139, .335), (.0125, .70)], 0, 0, "eiche_dunkel", 10)
    q.lathe([(.0127, .70), (.0127, .715)], 0, 0, "messing", 10)
    q.lathe([(.0123, .715), (.0066, 1.425)], 0, 0, "kiefer", 10)
    q.lathe([(.0066, 1.425), (.0066, 1.445), (.0050, 1.450)], 0, 0, "lack_blau", 10)
    b.add(q, T3(-.72, 0, .0150, ry=90) if liegend else T3())
    return b


def queuestaender(o, n=6, w=.80):
    """Wandhalter mit Queues, Dreieck und Kreide."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.022, .30, w / 2, 0, 1.62, "eiche_dunkel")
        b.sweep(rect(-w / 2 + .05, .36, w / 2 - .05, 1.56), [(0, .018), (0, .034), (.018, .038), (.03, .020)], front(0), "eiche_dunkel", closed=True)
        b.box(-w / 2 - .02, -.15, .16, w / 2 + .02, 0, .22, "eiche_dunkel")
        b.box(-w / 2 - .02, -.15, .06, w / 2 + .02, 0, .16, "eiche_dunkel")
        b.box(-w / 2 - .03, -.10, 1.60, w / 2 + .03, 0, 1.64, "eiche_dunkel")
        b.box(-w / 2, -.085, 1.20, w / 2, -.018, 1.235, "eiche_dunkel")
        for i in range(n):
            x = -w / 2 + .10 + i * (w - .20) / (n - 1)
            b.lathe([(.024, .22), (.024, .224), (.018, .2245)], x, -.095, "messing", 14)
            b.tube([(x - .020, -.075, 1.218), (x - .020, -.115, 1.218), (x + .020, -.115, 1.218), (x + .020, -.075, 1.218)], .005, "messing", 6)
            b.add(queue_(False), T3(x, -.095, .2246))
        for s in (-1, 1):                                     # Kreide auf der Ablage
            b.box(s * .30 - .011, -.07, 1.64, s * .30 + .011, -.048, 1.662, "lack_blau")
        p = [(-.15, 0), (.15, 0), (0, .26)]
        for q in range(3):
            b.tube([(w / 2 + .24 + p[q][0], -.020, 1.20 + p[q][1]), (w / 2 + .24 + p[(q + 1) % 3][0], -.020, 1.20 + p[(q + 1) % 3][1])], .012, "eiche", 8)
        b.tube([(w / 2 + .24, 0, 1.44), (w / 2 + .24, -.045, 1.44)], .006, "messing", 8)
        return b
    o.fix(piece(f"queuestaender_{n}_{w}", f, 0))


def billardleuchte(o, l=1.5, zd=.92):
    """Messingstange mit drei grünen Schirmen. Ursprung an der Decke."""
    def f():
        b = MeshBuilder()
        b.tube([(-l / 2, 0, -zd + .22), (l / 2, 0, -zd + .22)], .012, "messing", 12)
        for s in (-1, 1):
            b.tube([(s * l * .32, 0, 0), (s * l * .32, 0, -zd + .22)], .006, "messing", 8)
            b.lathe([(.045, -.016), (.045, -.004), (.030, 0)], s * l * .32, 0, "messing", 20)
            ki.ball(b, s * l / 2, 0, -zd + .22, .022, .022, .022, "messing", 12)
        for i in (-1, 0, 1):
            x = i * l / 3
            b.tube([(x, 0, -zd + .22), (x, 0, -zd + .15)], .010, "messing", 8)
            b.lathe([(.022, -zd + .13), (.036, -zd + .15), (.022, -zd + .165)], x, 0, "messing", 18)
            q = MeshBuilder()
            q.lathe([(.034, -zd + .145), (.075, -zd + .125), (.130, -zd + .065), (.165, 0 - zd), (.161, -zd), (.126, -zd + .061), (.072, -zd + .120), (.030, -zd + .140)], 0, 0, "lack_laden", 30)
            b.add(q, T3(x))
            reif(b, [(.158, -zd - .004), (.169, -zd - .004), (.169, -zd + .005), (.158, -zd + .005)], "messing", x, 0, 0, n=30)
            ki.ball(b, x, 0, -zd + .055, .042, .042, .048, "opalglas", 16)
        return b
    o.fix(piece(f"billardleuchte_{l}_{zd}", f, 0), solid=False)


def aufbau(o, z, gestreut=False, seed=1):
    """Kugeln: Dreieck am Fußpunkt oder angespieltes Feld. Länge entlang x."""
    r = random.Random(seed)
    if not gestreut:
        folge = [1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 13, 6, 14, 7, 15]
        i = 0
        for reihe in range(5):
            for k in range(reihe + 1):
                lose(o, piece(f"kugel_{folge[i]}", lambda: kugel(folge[i]), 0), .585 + reihe * .0505, (k - reihe / 2) * .0586, z, r.uniform(0, 6), .17)
                i += 1
        lose(o, piece("kugel_0", lambda: kugel(0), 0), -.60, .08, z, 0, .17)
        return
    orte = []
    for n in (0, 1, 3, 4, 6, 8, 9, 10, 12, 13, 15):
        while True:
            x, y = r.uniform(-1.02, 1.02), r.uniform(-.46, .46)
            if all(math.hypot(x - a, y - c) > .10 for a, c in orte) and abs(y - (.10 + .25 * x)) > .09:
                break
        orte.append((x, y))
        lose(o, piece(f"kugel_{n}", lambda: kugel(n), 0), x, y, z, r.uniform(0, 6), .17)


def punktetafel(o, z=1.6):
    """Zähltafel mit Schiebern auf Messingstangen."""
    def f():
        b = MeshBuilder()
        b.box(-.55, -.025, z - .24, .55, 0, z + .24, "eiche_dunkel")
        b.sweep(rect(-.55, z - .24, .55, z + .24), [(0, .0), (0, .045), (-.035, .045), (-.045, .020), (-.045, 0)], front(), "eiche_dunkel", closed=True)
        for j, m in enumerate(("lack_rot", "porzellan")):
            zz = z + .10 - j * .20
            b.box(-.49, -.030, zz - .045, .49, -.025, zz + .045, "tafel")
            b.tube([(-.49, -.052, zz), (.49, -.052, zz)], .004, "messing", 8)
            r = random.Random(j)
            links = 7 + j * 5
            for i in range(25):
                x = -.47 + i * .0165 if i < links else .47 - (24 - i) * .0165
                an(b, lambda q: q.lathe([(.006, 0), (.016, .003), (.016, .011), (.006, .014)], 0, 0, m if i % 5 != 4 else "messing", 12), x - .007, -.052, zz, 0, 90)
        return b
    o.fix(piece(f"punktetafel_{z}", f, .0005), solid=False)
    raumtext(o, "CLUB 147", .055, 0, -.028, z, "schriftgold", "Limelight", .002)


def musikbox(o):
    """Jukebox mit Leuchtröhren; E an den Wähltasten spielt."""
    w, d = .82, .56

    def bogen(r, z0=.86):
        return [(-r, .10)] + [(-r, z0)] + [(-r * math.cos(a), z0 + r * math.sin(a)) for a in [math.pi * k / 16 for k in range(1, 16)]] + [(r, z0), (r, .10)]

    def f():
        b = MeshBuilder()
        b.prism(bogen(w / 2), [], 0, d, front(), "eiche_dunkel")
        b.box(-w / 2 + .02, -d + .02, 0, w / 2 - .02, -.02, .10, "lack_schwarz")
        for r, m, t_ in ((w / 2 - .03, "leuchtschrift", .016), (w / 2 - .075, "leuchtrot", .013), (w / 2 - .115, "leuchtgruen", .008)):
            p = bogen(r)
            b.tube([(x, -d - .010, max(z, .16)) for x, z in p], t_, m, 10)
        for r in (w / 2 - .055, w / 2 - .098):
            b.tube([(x, -d - .006, max(z, .16)) for x, z in bogen(r)], .007, "edelstahl", 8)
        i = w / 2 - .13
        b.prism([(-i, .80)] + [(-i * math.cos(a), .88 + i * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]] + [(i, .80)], [], d + .001, d + .004, front(), "lack_schwarz")
        for k in range(9):                                    # Platten im Fenster
            an(b, lambda q: q.lathe([(.082, 0), (.082, .002), (.028, .0022)], 0, 0, "lack_schwarz", 20), -.20 + k * .05 - .02, -d - .035 if False else -d - .010, .95, 0, 78)
        scheibe(b, .10, .003, "lack_schwarz", .0, -d - .010, 1.02, 60)
        scheibe(b, .035, .004, "lack_orange", .0, -d - .012, 1.0215, 60)
        b.box(-i, -d - .05, .66, i, -d, .69, "edelstahl")
        an(b, lambda q: (q.box(-i, 0, 0, i, .012, .13, "papier_creme"), [q.box(-i + .02 + c * .095, -.002, .012 + e_ * .028, -i + .100 + c * .095, 0, .034 + e_ * .028, ("papier", "k_senf")[(c + e_) % 2]) for c in range(6) for e_ in range(4)]), 0, -d - .045, .69, rx=-18)
        b.prism([(-i, .18), (i, .18), (i, .62), (-i, .62)], [], d + .0, d + .006, front(), "stoff_ziegel")
        for k in range(7):
            x = -i + .035 + k * (2 * i - .07) / 6
            b.box(x - .008, -d - .020, .18, x + .008, -d - .006, .62, "edelstahl")
        reif(b, [(.09, 0), (.115, 0), (.115, .016), (.09, .016)], "messing", 0, -d - .012, .40, 90, n=30)
        return b
    o.fix(piece("musikbox", f, 0), 0, -.02)
    raumtext(o, "MELODIA", .042, 0, -d - .030, .40, "schriftgold", "Limelight", .002)

    def tasten_():
        b = MeshBuilder()
        for k in range(10):
            b.box(-.225 + k * .046, -.03, 0, -.19 + k * .046, 0, .014, ("lack_weiss", "lack_rot")[k % 5 == 0])
        return b
    n = o.move(piece("musikboxtasten", tasten_, .002), 0, -d - .035, .692, ("kipp", 4))
    o.geraet("klang", n, 0, -d, .5, datei="radio")


def zapfanlage(o, x, y, z):
    """Messingsäule mit drei Zapfhähnen; der mittlere läuft."""
    def f():
        b = MeshBuilder()
        b.lathe([(.075, 0), (.075, .012), (.045, .022), (.040, .05), (.040, .34), (.050, .36), (.050, .40), (.020, .43), (.012, .45), (.020, .465), (.002, .475)], 0, 0, "messing", 28)
        b.tube([(-.17, 0, .34), (.17, 0, .34)], .026, "messing", 16)
        for s in (-1, 1):
            ki.ball(b, s * .175, 0, .34, .032, .032, .032, "messing", 14)
        for i in (-1, 0, 1):
            b.tube([(i * .12, 0, .34), (i * .12, -.07, .34), (i * .12, -.08, .29)], .010, "edelstahl", 10)
            if i:
                b.lathe([(.007, .355), (.012, .37), (.015, .44), (.010, .475)], i * .12, -.055, "eiche_dunkel" if i < 0 else "lack_schwarz", 14)
        b.box(-.20, -.17, 0, .20, -.05, .012, "edelstahl")
        for i in range(9):
            b.box(-.19 + i * .043, -.16, .012, -.165 + i * .043, -.06, .014, "lack_schwarz")
        return b
    o.fix(piece("zapfsaeule", f, 0), x, y, z, solid=False)

    def griff():
        b = MeshBuilder()
        b.lathe([(.007, 0), (.012, .015), (.015, .085), (.010, .12)], 0, 0, "lack_wein", 14)
        return b
    n = o.move(piece("zapfgriff", griff, 0), x, y - .055, z + .355, ("kipp", 32))
    o.geraet("wasser", n, x, y - .081, z + .285, l=.27)


def bierglas(b, x, y, z, voll=True):
    b.lathe([(.030, z), (.032, z + .004), (.037, z + .15), (.035, z + .15), (.030, z + .008), (.001, z + .007)], x, y, "aquariumglas", 18)
    if voll:
        b.lathe([(.0292, z + .009), (.0335, z + .115)], x, y, "lack_ocker", 18)
        b.lathe([(.0336, z + .1155), (.0350, z + .144), (.020, z + .152), (.001, z + .154)], x, y, "stoff_weiss", 18)


def kartentisch(o):
    """Runder Spieltisch mit grünem Tuch, Karten und Jetons."""
    def f():
        b = MeshBuilder()
        b.lathe([(.30, 0), (.32, .02), (.30, .05), (.08, .09), (.055, .14), (.07, .30), (.10, .42), (.06, .52), (.09, .60), (.22, .68), (.24, .70)], 0, 0, "eiche_dunkel", 32)
        b.lathe([(.58, .700), (.62, .710), (.64, .735), (.63, .760), (.58, .765), (.545, .752)], 0, 0, "eiche_dunkel", 48)
        b.lathe([(.55, .752), (.55, .7535), (.0005, .7540)], 0, 0, "stoff_gruen", 48)
        r = random.Random(6)
        for s in range(4):                                    # Kartenfächer und Jetonstapel
            q = MeshBuilder()
            for i in range(5):
                m = MeshBuilder()
                m.box(-.030, 0, 0, .030, .088, .0004, "papier")
                if s == 0:
                    flaeche(m, -.022, .066, -.014, .078, ("lack_rot", "lack_schwarz")[i % 2], .0008)
                    ki.kreis = None
                    flaeche(m, -.010, .034, .010, .054, ("lack_rot", "lack_schwarz")[i % 2], .0008)
                else:
                    flaeche(m, -.026, .004, .026, .084, "lack_wein", .0008)
                q.add(m, T3(0, -.05, .0006 * i, rz=22 - i * 11))
            b.add(q, T3(.36 * math.sin(s * HALF), -.36 * math.cos(s * HALF), .7545, rz=s * 90))
            for k in range(3):
                x, y = .36 * math.sin(s * HALF + .42) + .045 * k * math.cos(s * HALF), -.36 * math.cos(s * HALF + .42) + .045 * k * math.sin(s * HALF)
                n = r.randint(3, 9)
                for i in range(n):
                    b.lathe([(.0185, .7545 + i * .0034), (.0195, .7550 + i * .0034), (.0195, .7575 + i * .0034), (.0185, .7578 + i * .0034)], x, y, ("lack_rot", "lack_blau", "lack_schwarz")[k] if i % 2 else ("lack_rot", "lack_blau", "lack_schwarz")[k], 14)
        for i in range(12):
            x, y = r.uniform(-.09, .09), r.uniform(-.09, .09)
            scheibe(b, .0195, .0034, r.choice(("lack_rot", "lack_blau", "lack_weiss", "lack_gruen")), x, y, .7545 + (i % 3) * .0034, n=14, fase=.0004)
        return b
    o.fix(piece("kartentisch", f, 0))


def dartplatz(o, z=1.73):
    """Dartscheibe im Holzkasten mit Türen, Pfeile stecken."""
    def f():
        b = MeshBuilder()
        b.box(-.62, -.010, z - .62, .62, 0, z + .55, "kork")
        b.sweep(rect(-.62, z - .62, .62, z + .55), [(0, 0), (0, .026), (-.03, .026), (-.03, 0)], front(), "eiche_dunkel", closed=True)
        frame_rect(b, -.29, z - .29, .29, z + .29, .022, -.085, -.010, "eiche_dunkel")
        for x, zz, a in ((-.03, .04, 4), (.045, -.02, -5), (.01, .11, 2)):
            q = MeshBuilder()
            q.lathe([(.0006, 0), (.0012, .03), (.0035, .035), (.0035, .080), (.0018, .085), (.0018, .125)], 0, 0, "messing", 8)
            for k in range(2):
                an(q, lambda p: p.prism([(0, .115), (.017, .128), (.017, .150), (0, .160), (-.017, .150), (-.017, .128)], [], -.0004, .0004, lambda u, v, d: (u, d, v), "lack_rot"), rz=90 * k + 45)
            b.add(q, T3(x, -.055, z + zz, 90 + a, 0, 0))
        return b
    o.fix(piece(f"dartkasten_{z}", f, .001), solid=False)
    o.p("dartboard", 0, -.012, z, mode="wall")

    def fluegel_(q):
        b = MeshBuilder()
        x0, x1 = (0, .285) if q < 0 else (-.285, 0)
        b.box(x0 + .002, -.020, -.29, x1 - .002, 0, .29, "eiche_dunkel")
        b.box(x0 + .03, .0, -.24, x1 - .03, .003, .24, "tafel")
        for i in range(4):
            b.box(x0 + .05, .003, .17 - i * .06, x0 + .09 + .03 * (i % 3), .0038, .177 - i * .06, "papier")
        ki.ball(b, (x1 - .025) if q < 0 else (x0 + .025), -.026, 0, .009, .009, .009, "messing", 10)
        return b
    # Türen stehen offen, E schließt sie
    for q in (-1, 1):
        def off():
            b = MeshBuilder()
            b.add(fluegel_(q), T3(rz=-165 if q < 0 else 165))
            return b
        o.move(piece(f"darttuer_{q}", off, .001), q * .29, -.088, z, ("dreh", 165 if q < 0 else -165))


def stehtisch(o, m="eiche_dunkel"):
    def f():
        b = MeshBuilder()
        b.lathe([(.24, 0), (.245, .010), (.10, .030), (.032, .045), (.030, 1.03), (.08, 1.05)], 0, 0, "schmiedeeisen", 30)
        b.lathe([(.315, 1.05), (.33, 1.06), (.33, 1.08), (.32, 1.09)], 0, 0, m, 40)
        return b
    o.fix(piece("stehtisch", f, 0))


def urinal(o, z=.60):
    def f():
        b = MeshBuilder()
        R = lambda w, d, zz, cy: ellipse_ring(0, cy, w, d, zz, 2.6, 32)
        loft(b, [R(.10, .08, z - .08, -.10), R(.16, .15, z, -.16), R(.175, .175, z + .10, -.18), R(.172, .13, z + .30, -.135), R(.165, .085, z + .52, -.09), R(.15, .06, z + .56, -.065)], "porzellan")
        an(b, lambda q: loft(q, [ellipse_ring(0, 0, .125 * k, .19 * k, zz, 2.4, 28) for k, zz in ((1.0, 0), (.96, -.03), (.75, -.07), (.3, -.085))], "porzellan"), 0, -.255, z + .28, rx=74)
        scheibe(b, .022, .004, "edelstahl", 0, -.215, z + .165, n=16)
        b.tube([(0, -.05, z + .56), (0, -.05, z + .80), (0, 0, z + .80)], .012, "edelstahl", 10)
        return b
    o.fix(piece(f"urinal_{z}", f, 0))
    n = o.move(piece("wc_taste", lambda: MeshBuilder(), 0) if False else piece("urinaltaste", _druecker, 0), 0, -.062, z + .70, ("kipp", 8))
    o.geraet("klang", n, 0, -.1, z + .4, datei="spuelung")


def _druecker():
    b = MeshBuilder()
    scheibe(b, .024, .014, "edelstahl", 0, 0, 0, 90)
    return b


# ==== Praxen ==================================================================================================
def empfang(o, l=1.9, front="eiche", platte="lack_weiss", schriftzug=None):
    """Empfangstheke mit Lamellenfront und Lichtfuge. Rückseite (Arbeitsplatz) bei y = 0, Front -y, Ursprung Mitte."""
    def f():
        b, d = MeshBuilder(), .78
        b.box(-l / 2 + .04, -d + .07, 0, l / 2 - .04, -d + .10, .10, "lack_schwarz")
        b.box(-l / 2, -d + .04, .10, l / 2, -d + .07, 1.06, "lack_anthrazit")
        n = round(l / .042)
        for i in range(n):
            x = -l / 2 + (i + .5) * l / n
            b.box(x - .013, -d + .012, .10, x + .013, -d + .04, 1.02, front)
        for s in (-1, 1):
            b.box(s * l / 2 - (.03 if s > 0 else 0), -d + .012, 0, s * l / 2 + (.03 if s < 0 else 0), 0, .72, front)
            b.box(s * l / 2 - (.03 if s > 0 else 0), -d + .012, .72, s * l / 2 + (.03 if s < 0 else 0), -d + .34, 1.06, front)
        b.box(-l / 2 + .03, -d + .068, 1.030, l / 2 - .03, -d + .082, 1.045, "leuchtweiss")
        b.box(-l / 2 - .02, -d - .02, 1.06, l / 2 + .02, -d + .36, 1.10, platte)
        b.box(-l / 2 + .03, -d + .07, .72, l / 2 - .03, .0, .75, platte)
        b.box(-l / 2 + .03, -.40, .60, l / 2 - .03, -.38, .72, front)
        return b
    o.fix(piece(f"empfang_{l}_{front}_{platte}", f, .002))
    if schriftzug:
        raumtext(o, schriftzug, .085, 0, -.772, .62, "messing", "Playfair", .006)
    rechner(o.neu(-.30, 0, 0, math.pi), 0, .47, .751, 0, .52)


def telefon(o, x, y, z, rot=0.0):
    def f():
        b = MeshBuilder()
        b.prism([(0, 0), (-.19, 0), (-.19, .02), (0, .065)], [], -.10, .10, side(), "lack_schwarz")
        loft(b, [[(p[0], p[1], z_) for p in ki.rrect(-.095, -.185, -.045, .0, .02, 3)] for z_ in (.055, .085)], "lack_schwarz")
        a = math.degrees(math.atan2(.045, .19))
        def feld(q):
            q.box(-.02, .115, 0, .085, .16, .002, "leuchtgruen")
            for i in range(3):
                for j in range(4):
                    q.box(-.015 + i * .034, .015 + j * .024, 0, .011 + i * .034, .032 + j * .024, .005, "lack_grau")
        an(b, feld, 0, -.19, .0205, rx=a)
        return b
    o.fix(piece("telefon", f, .001), x, y, z, rot, solid=False)


def zeitschriften(o, x, y, z, n=5, seed=0):
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for i in range(n):
            q = MeshBuilder()
            m = ("k_ziegel", "k_taube", "k_senf", "k_salbei", "lack_wein", "k_nacht")[(i + seed) % 6]
            q.box(-.105, -.14, 0, .105, .14, .0035, "papier")
            flaeche(q, -.105, -.14, .105, .14, m, .0038)
            flaeche(q, -.09, .085, .07, .125, "papier", .0042)
            flaeche(q, -.07, -.10, .07, .06, ("k_creme", "k_nebel", "papier_ziegel")[i % 3], .0042)
            b.add(q, T3((i - n / 2) * .075 * (1 if seed % 2 else .3), r.uniform(-.03, .03), i * .0043, rz=r.uniform(-18, 18)))
        return b
    o.fix(piece(f"zeitschriften_{n}_{seed}", f, 0), x, y, z + .0005, solid=False)


def wasserspender(o):
    """Wasserspender; der Hebel lässt Wasser laufen."""
    def f():
        b = MeshBuilder()
        polster(b, -.16, -.34, 0, .16, -.02, .98, .03, "lack_weiss")
        b.box(-.12, -.345, .60, .12, -.335, .86, "lack_grau")
        b.box(-.12, -.40, .58, .12, -.335, .60, "lack_grau")
        for x, m in ((-.05, "lack_blau"), (.05, "lack_rot")):
            b.box(x - .016, -.385, .80, x + .016, -.335, .83, m)
            b.tube([(x, -.375, .80), (x, -.375, .775)], .008, "lack_weiss", 8)
        b.lathe([(.05, .98), (.05, 1.02), (.13, 1.07), (.135, 1.10), (.130, 1.16), (.135, 1.18), (.130, 1.24), (.135, 1.26), (.135, 1.36), (.10, 1.385), (.001, 1.39)], 0, -.18, "aquariumglas", 26)
        b.lathe([(.045, 1.0), (.126, 1.075), (.126, 1.27), (.001, 1.272)], 0, -.18, "aquariumglas", 26)
        for i in range(5):
            b.lathe([(.030, .62 + i * .012), (.036, .70 + i * .012), (.034, .70 + i * .012)], .19, -.18, "papier", 14) if False else None
        return b
    o.fix(piece("wasserspender", f, 0))

    def h_():
        b = MeshBuilder()
        b.box(-.013, -.03, 0, .013, .01, .010, "lack_blau")
        return b
    n = o.move(piece("spenderhebel", h_, .001), -.05, -.385, .832, ("kipp", 14))
    o.geraet("wasser", n, -.05, -.375, .775, l=.175)


def liege(o, m="k_nebel", bezug_="stoff_weiss"):
    """Untersuchungsliege, Kopfende bei +y; E stellt das Kopfteil hoch. Mitte im Ursprung, 1,95 × 0,66 m."""
    def f():
        b = MeshBuilder()
        for x in (-.27, .27):
            for y in (-.80, .80):
                b.tube([(x, y, .02), (x, y, .60)], .019, "edelstahl", 12)
                b.lathe([(.024, 0), (.024, .03)], x, y, "gummi", 12)
            b.tube([(x, -.92, .60), (x, .92, .60)], .019, "edelstahl", 12)
            b.tube([(x, -.80, .22), (x, .80, .22)], .013, "edelstahl", 10)
        for y in (-.92, -.80, .32, .80, .92):
            b.tube([(-.27, y, .60), (.27, y, .60)], .015, "edelstahl", 10)
        polster(b, -.33, -.97, .62, .33, .30, .73, .035, m, .006)
        b.box(-.25, -.965, .7365, .25, .30, .7385, "papier")
        b.box(-.26, -.70, .23, .26, .70, .245, "lack_weiss")
        def rolle(q):
            q.lathe([(.012, -.28), (.05, -.28), (.05, .28), (.012, .28)], 0, 0, "papier", 20)
        an(b, rolle, 0, 1.0, .60, 0, 90)
        for s in (-1, 1):
            b.box(s * .285 - .004, .92, .585, s * .285 + .004, 1.02, .615, "edelstahl")
        return b

    def kopf():
        b = MeshBuilder()
        polster(b, -.33, .005, .0, .33, .66, .11, .035, m, .006)
        b.box(-.25, .005, .1165, .25, .64, .1185, "papier")
        mo.pillow(b, 0, .47, .150, .42, .28, .09, bezug_, 0, 0, 2)
        b.box(-.25, .02, -.015, .25, .60, .0, "lack_grau")
        return b
    o.fix(piece(f"liege_{m}", f, 0))
    o.move(piece(f"liegenkopf_{m}", kopf, 0), 0, .305, .62, ("kipp", 38))


def sehtafel(o, z=1.60):
    """Beleuchtete Sehtafel mit Buchstabenreihen."""
    def f():
        b = MeshBuilder()
        b.box(-.20, -.05, z - .40, .20, 0, z + .40, "lack_weiss")
        b.box(-.180, -.052, z - .38, .180, -.050, z + .38, "opalglas")
        b.sweep(rect(-.205, z - .405, .205, z + .405), [(0, 0), (0, .058), (.020, .058), (.020, .045)], front(), "lack_anthrazit", closed=True)
        flaeche_rot = rect(-.10, z - .175, .10, z - .172)
        b.box(-.12, -.0526, z - .152, .12, -.052, z - .148, "lack_rot")
        b.box(-.12, -.0526, z - .262, .12, -.052, z - .258, "lack_gruen")
        return b
    o.fix(piece(f"sehtafel_{z}", f, .0008), solid=False)
    zz = z + .30
    for t_, g in (("E", .130), ("F P", .095), ("T O Z", .070), ("L P E D", .052), ("P E C F D", .040), ("E D F C Z P", .030), ("F E L O P Z D", .022), ("D E F P O T E C", .016)):
        o.fix(h.text_mesh(t_, g, "lack_schwarz", .0004), 0, -.0525, zz, solid=False)
        zz -= g * .62 + .036 if g > .05 else g * .7 + .028


def personenwaage(o):
    """Säulenwaage mit Laufgewicht; das Gewicht lässt sich verschieben."""
    def f():
        b = MeshBuilder()
        b.prism(ki.rrect(-.19, -.52, .19, -.06, .04, 4), [], .02, .075, plan(), "lack_weiss")
        b.box(-.165, -.49, .075, .165, -.13, .080, "gummi")
        for i in range(11):
            b.box(-.155, -.48 + i * .031, .080, .155, -.468 + i * .031, .083, "gummi")
        for x in (-.15, .15):
            for y in (-.48, -.10):
                b.lathe([(.02, 0), (.02, .02)], x, y, "gummi", 10)
        b.box(-.035, -.105, .06, .035, -.055, 1.36, "lack_weiss")
        b.tube([(0, -.08, 1.36), (0, -.08, 1.42)], .012, "edelstahl", 10)
        b.box(-.26, -.095, 1.42, .26, -.065, 1.445, "edelstahl")
        b.box(-.26, -.095, 1.47, .26, -.065, 1.485, "edelstahl")
        for s in (-1, 1):
            b.box(s * .26 - .008, -.10, 1.40, s * .26 + .008, -.06, 1.50, "lack_weiss")
        for i in range(27):
            b.box(-.235 + i * .018, -.0962, 1.432, -.234 + i * .018, -.095, 1.445 if i % 5 == 0 else 1.440, "lack_schwarz")
        b.tube([(0, -.045, 1.36), (0, -.045, 2.05)], .008, "edelstahl", 8)
        b.box(-.009, -.052, 1.70, .009, -.045, 2.05, "lack_gelb")
        b.tube([(0, -.045, 1.78), (0, -.30, 1.78)], .006, "edelstahl", 8)
        return b
    o.fix(piece("personenwaage", f, .001))

    def g():
        b = MeshBuilder()
        b.box(-.024, -.022, -.030, .024, .022, .035, "lack_schwarz")
        b.tube([(0, 0, .035), (0, 0, .055)], .006, "edelstahl", 8)
        return b
    o.move(piece("laufgewicht", g, .003), -.12, -.080, 1.432, ("zug", 22), HALF)


def glasschrank(o, w=.90, hh=1.85, seed=2):
    """Instrumentenschrank aus lackiertem Stahl mit Glastüren, gefüllt."""
    d = .38

    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for x in (-w / 2, w / 2 - .025):
            for y in (-d, -.025):
                b.box(x, y, 0, x + .025, y + .025, hh, "lack_weiss")
        for z in (.12, .55, hh - .025):
            b.box(-w / 2, -d, z, w / 2, 0, z + .025, "lack_weiss")
        b.box(-w / 2 + .02, -.012, .12, w / 2 - .02, -.004, hh, "lack_weiss")
        for s in (-1, 1):
            b.box(s * (w / 2 - .010) - .003, -d + .025, .57, s * (w / 2 - .010) + .003, -.025, hh - .02, "aquariumglas")
            b.box(s * (w / 2 - .010) - .008, -d + .02, .14, s * (w / 2 - .010) + .008, -.02, .56, "lack_weiss")
        for z in (.88, 1.20, 1.50):
            b.box(-w / 2 + .02, -d + .03, z, w / 2 - .02, -.015, z + .006, "aquariumglas")
        for z in (.886, 1.206):                               # Schalen mit Instrumenten
            for i in range(2):
                x = -w / 4 + i * w / 2
                b.prism(ki.rrect(x - .17, -d + .07, x + .17, -.08, .03, 3), [ki.rrect(x - .165, -d + .075, x + .165, -.085, .026, 3)[::-1]], z, z + .028, plan(), "edelstahl")
                b.box(x - .16, -d + .08, z, x + .16, -.09, z + .003, "edelstahl")
                for k in range(6):
                    a = x - .13 + k * .05
                    b.tube([(a, -d + .11, z + .010), (a + r.uniform(-.01, .01), -.13, z + .012)], .003, "edelstahl", 6)
                    if k % 2:
                        for q in (-1, 1):
                            b.tube([(a + q * .012 + .010 * math.cos(TAU * j / 10), -d + .11 + .010 * math.sin(TAU * j / 10), z + .012) for j in range(11)], .002, "edelstahl", 5)
        return b
    o.fix(piece(f"glasschrank_{w}_{hh}", f, .0015))
    for k, s in (("l", -1), ("r", 1)):
        def tuer():
            b, W = MeshBuilder(), w / 2 - .004
            frame_rect(b, .002, .572, W, hh - .004, .035, -.020, 0, "lack_weiss")
            b.box(.03, -.013, .60, W - .03, -.008, hh - .03, "aquariumglas")
            b.box(.002, -.020, .13, W, 0, .562, "lack_weiss")
            b.tube([(W - .02, -.020, 1.10), (W - .02, -.045, 1.10), (W - .02, -.045, 1.22), (W - .02, -.020, 1.22)], .005, "edelstahl", 8)
            if k == "r":
                b.v = [(-p[0], p[1], p[2]) for p in b.v]
            return b
        o.move(piece(f"glasschranktuer_{w}_{hh}_{k}", tuer, .001), s * w / 2, -d, 0, ("dreh", -95 if k == "l" else 95))
    r = random.Random(seed)
    for x in (-.30, -.17, -.04, .10, .23, .33):
        n = r.choice((["_bottle_dark_a", "_bottle_dark_a_lid"], ["_bottle_dark_d", "_bottle_dark_d_cork"], ["_bottle_clear_b", "_bottle_clear_b_cork"], ["_beaker_med"]))
        o.p("chemistry_set", x * w / .9, -.19, 1.507, 0, only=n, solid=False)
    o.p("medical_box", 0, -.19, .576, 0, solid=False, scale=.9)


def rollhocker(o, x=0, y=0, m="k_nebel", hh=.52):
    def f():
        b = MeshBuilder()
        for i in range(5):
            a = TAU * i / 5
            c, s = math.cos(a), math.sin(a)
            b.tube([(0, 0, .09), (.24 * c, .24 * s, .058)], .012, "edelstahl", 8)
            scheibe(b, .026, .020, "gummi", .24 * c - .010 * s, .24 * s + .010 * c, .026, 90, 0, math.degrees(a), n=14)
        b.lathe([(.026, .08), (.026, .22), (.015, .225), (.015, hh - .05)], 0, 0, "edelstahl", 16)
        b.lathe([(.10, hh - .055), (.17, hh - .050), (.185, hh - .03), (.185, hh - .005), (.170, hh + .012), (.001, hh + .016)], 0, 0, m, 30)
        reif(b, [(.183, hh - .040), (.190, hh - .040), (.190, hh - .028), (.183, hh - .028)], "edelstahl")
        return b
    lose(o, piece(f"rollhocker_{m}_{hh}", f, 0), x, y, 0, .3, 5)


def wirbelsaeule(o, x, y, z, k=.62):
    """Modell der Wirbelsäule mit Becken auf Ständer."""
    def f():
        b = MeshBuilder()
        b.box(-.13, -.10, 0, .13, .10, .022, "eiche_dunkel")
        b.tube([(0, .055, .02), (0, .055, .90), (0, .03, .93)], .005, "edelstahl", 8)
        kurve = lambda t: .035 * math.sin(t * TAU * 1.05 + .4) + .012
        n = 24
        z_ = .20
        for i in range(n):
            t = i / (n - 1)
            r = .030 - .013 * t
            hz = .0235 - .008 * t
            yy = kurve(t)
            b.lathe([(r * .93, z_), (r, z_ + .002), (r * .86, z_ + hz * .5), (r, z_ + hz - .002), (r * .93, z_ + hz)], 0, yy, "papier_creme", 14)
            b.lathe([(r * .90, z_ + hz), (r * .97, z_ + hz + .003), (r * .90, z_ + hz + .006)], 0, yy, "k_taube", 14)
            b.prism([(yy + r * .7, z_ + hz * .75), (yy + r + .034 - .012 * t, z_ - .006 - .006 * (.3 < t < .8)), (yy + r + .034 - .012 * t, z_ + .006), (yy + r * .7, z_ + hz * .95)], [], -.0045, .0045, side(), "papier_creme")
            for s in (-1, 1):
                b.tube([(s * r * .7, yy + r * .6, z_ + hz * .6), (s * (r + .024 - .008 * t), yy + r * 1.0, z_ + hz * .7)], .0048, "papier_creme", 7)
            z_ += hz + .006
        for s in (-1, 1):                                     # Becken
            def schaufel(u, v):
                a = -.4 + u * 2.3
                q = .045 + .065 * v
                return s * (.018 + q * math.sin(a) * .95), .020 + .055 * (1 - v) - q * .75 * math.cos(a) + .02, .115 + .11 * v - .018 * math.cos(a * 1.3)
            ki.slab(b, schaufel, 12, 6, .007, "papier_creme", "papier_creme")
        b.prism([(-.030, .20), (.030, .20), (.010, .115), (-.010, .115)], [], -.045, -.025, front(), "papier_creme")
        return b
    q = MeshBuilder()
    q.add(f(), Matrix.Scale(k, 4))
    o.fix(piece(f"wirbelsaeule_{k}", lambda: q, 0), x, y, z, solid=False)


def zentrifuge(o, x, y, z):
    def f():
        b = MeshBuilder()
        polster(b, -.17, -.40, .012, .17, -.02, .20, .035, "lack_weiss")
        b.prism([(-.41, .06), (-.40, .16), (-.405, .16), (-.415, .06)], [], -.13, .13, side(), "lack_grau")
        for i in range(3):
            scheibe(b, .013, .012, "lack_schwarz", .02 + i * .04, -.408, .105, 90, n=14)
        b.box(-.11, -.414, .085, -.02, -.406, .13, "leuchtgruen")
        return b
    o.fix(piece("zentrifuge", f, 0), x, y, z, solid=False)

    def d():
        b = MeshBuilder()
        b.lathe([(.001, 0), (.145, 0), (.150, .008), (.140, .030), (.08, .046), (.001, .050)], 0, -.17, "k_taube", 32)
        b.box(-.02, -.325, .004, .02, -.31, .020, "edelstahl")
        return b
    n = o.move(piece("zentrifugendeckel", d, 0), x, y - .045, z + .202, ("kipp", -70))
    o.geraet("klang", n, x, y, z + .2, datei="motor")


def probenstaender(o, x, y, z, seed=1):
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for zz in (0, .035, .075):
            b.box(-.13, -.035, zz, .13, .035, zz + .004, "lack_weiss")
        for s in (-1, 1):
            b.box(s * .13 - .003, -.035, 0, s * .13 + .003, .035, .079, "lack_weiss")
        for i in range(9):
            for j in range(2):
                a, c = -.112 + i * .028, -.016 + j * .032
                m = r.choice(("lack_wein", "lack_wein", "lack_ocker", "aquariumglas"))
                b.lathe([(.004, .005), (.0075, .012), (.0075, .10), (.001, .101)], a, c, m, 9)
                b.lathe([(.009, .10), (.009, .118), (.007, .12)], a, c, r.choice(("lack_rot", "k_taube", "lack_gelb", "lack_gruen")), 9)
        return b
    o.fix(piece(f"probenstaender_{seed}", f, 0), x, y, z, solid=False)


def poster(o, art, x=0, z=1.6, w=.60, hh=.84):
    """Gerahmte Lehrtafel: skelett, zahn oder auge."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.010, z - hh / 2, w / 2, 0, z + hh / 2, "papier_creme")
        b.sweep(rect(-w / 2, z - hh / 2, w / 2, z + hh / 2), [(.0, 0), (.0, .022), (-.020, .022), (-.020, 0)], front(), "eiche_dunkel", closed=True)
        r = random.Random(3)

        def bild(q):
            L = lambda p, m="k_grau", t=.006: [linie(q, *a, *c, t, m) for a, c in zip(p, p[1:])]
            def fl(p, m, zz=.0014):
                q.face([(*a, zz) for a in p], m, False, True)
            K = lambda x_, y_, rx, ry, n=26: [(x_ + rx * math.cos(TAU * k / n), y_ + ry * math.sin(TAU * k / n)) for k in range(n)]
            if art == "skelett":
                fl(K(0, .30, .036, .046), "k_grau")
                fl(K(-.014, .305, .010, .011), "papier_creme", .0018)
                fl(K(.014, .305, .010, .011), "papier_creme", .0018)
                fl(rect(-.018, .245, .018, .265), "k_grau")
                for i in range(15):
                    fl(rect(-.007, .232 - i * .0175, .007, .244 - i * .0175), "k_grau")
                L([(-.095, .215), (0, .205), (.095, .215)], t=.008)
                for i in range(8):
                    a = .034 + .030 * math.sin((i + 1.5) * .32)
                    y = .195 - i * .020
                    for s in (-1, 1):
                        p = [(s * (a + .018) * math.sin(k * math.pi / 8), y - .022 * (1 - math.cos(k * math.pi / 8)) + .010 * math.sin(k * math.pi / 8)) for k in range(8)]
                        L(p, t=.0045)
                for s in (-1, 1):
                    fl([(s * a, c) for a, c in ((.008, -.030), (.062, .000), (.066, -.030), (.040, -.060), (.012, -.062))][::1 if s < 0 else -1][::-1], "k_grau")
                    L([(s * .095, .212), (s * .125, .080)], t=.010)
                    L([(s * .125, .072), (s * .140, -.045)], t=.006)
                    L([(s * .131, .072), (s * .150, -.043)], t=.005)
                    for k in range(4):
                        L([(s * (.138 + k * .006), -.052), (s * (.136 + k * .011), -.095)], t=.0032)
                    L([(s * .050, -.045), (s * .042, -.195)], t=.012)
                    fl(K(s * .042, -.202, .010, .010, 12), "k_grau", .0017)
                    L([(s * .040, -.212), (s * .038, -.350)], t=.009)
                    L([(s * .049, -.212), (s * .045, -.348)], t=.004)
                    L([(s * .036, -.356), (s * .062, -.368)], t=.010)
            elif art == "auge":
                fl(K(0, .06, .19, .19, 40), "k_creme")
                fl(K(0, .06, .175, .175, 40), "papier_ziegel", .0017)
                fl(K(.01, .06, .155, .155, 40), "k_nebel", .0020)
                fl(K(-.172, .06, .040, .085, 24), "k_taube", .0023)
                fl(K(-.150, .06, .030, .058, 24), "papier", .0026)
                L([(.18, .03), (.25, -.03)], "k_senf", .035)
                for k in range(7):
                    a = -1.1 + k * .36
                    L([(.17 * math.cos(a), .06 + .17 * math.sin(a)), (.12 * math.cos(a + .2), .06 + .12 * math.sin(a + .2))], "lack_rot", .0025)
            else:
                za = [(-.085, .19), (-.095, .09), (-.075, .02), (-.070, -.10), (-.040, -.20), (-.022, -.10), (0, -.03), (.022, -.10), (.040, -.20), (.070, -.10), (.075, .02), (.095, .09), (.085, .19), (.045, .215), (0, .190), (-.045, .215)]
                p = [(v.x, v.y) for v in ki.smooth([(*a, 0) for a in za + za[:1]], 4)][:-1]
                fl([(x_ * 1.55, y_ * 1.35 + .04) for x_, y_ in p], "k_grau")
                fl([(x_ * 1.48, y_ * 1.30 + .04) for x_, y_ in p], "papier", .0017)
                fl([(x_ * .98, y_ * 1.06 + .02) for x_, y_ in p], "k_senf", .0020)
                fl([(x_ * .52, y_ * .82 + .01) for x_, y_ in p], "lack_rosa", .0023)
                fl(rect(-.25, -.055, -.112, -.018), "k_ziegel_hell", .0012)
                fl(rect(.112, -.055, .25, -.018), "k_ziegel_hell", .0012)
            for i in range(5):                                # Beschriftung
                s = 1 if i % 2 else -1
                y = .26 - i * .12
                if art != "skelett":
                    L([(s * .10, y - .06), (s * .20, y)], "lack_schwarz", .0012)
                schrift(q, s * .245 - .035, y + .004, .07, .008, r, "lack_schwarz")
            schrift(q, -.16, hh / 2 - .060, .32, .024, r, "lack_wein" if art == "zahn" else "k_nacht")
        an(b, bild, 0, -.0105, z, 90)
        return b
    o.fix(piece(f"poster_{art}_{z}", f, 0), x, solid=False)


def ultraschall(o):
    """Fahrbares Ultraschallgerät; der Bildschirm lässt sich einschalten."""
    def f():
        b = MeshBuilder()
        for sx in (-1, 1):
            b.box(sx * .22 - .03, -.52, .08, sx * .22 + .03, -.02, .13, "lack_grau")
            for y in (-.48, -.06):
                scheibe(b, .045, .03, "gummi", sx * .22 - .015, y, .046, 0, 90, n=18)
        polster(b, -.20, -.42, .13, .20, -.04, .74, .03, "lack_weiss")
        for i in range(3):
            b.box(-.17, -.424, .20 + i * .15, .17, -.418, .31 + i * .15, "k_nebel")
        an(b, lambda q: (polster(q, -.27, -.32, 0, .27, 0, .07, .025, "lack_weiss"), [q.box(-.22 + i * .036, -.28 + j * .036, .070, -.193 + i * .036, -.253 + j * .036, .077, ("lack_grau", "k_taube")[(i * j) % 5 == 4]) for i in range(8) for j in range(5)], [scheibe(q, .016, .016, "lack_schwarz", .13 + (i % 2) * .06, -.24 + (i // 2) * .07, .070, n=14) for i in range(6)]), 0, -.22, .78, rx=10)
        b.tube([(0, -.12, .74), (0, -.12, 1.10)], .025, "edelstahl", 14)
        b.box(-.24, -.17, 1.06, .24, -.13, 1.40, "lack_grau")
        for i in range(3):
            x = .29
            y = -.44 + i * .09
            b.tube([(x, y, .84), (x, y, .92)], .018, "lack_weiss", 12)
            b.tube([(x, y, .92), (x, y, .955)], .024, "lack_schwarz", 12)
            b.tube(ki.fein([(x, y, .84), (x + .03, y, .55 - i * .06), (x - .02, y + .04, .42), (.20, -.20, .60)], 4), .005, "lack_schwarz", 6)
        b.box(.265, -.47, .86, .315, -.23, .875, "lack_grau")
        return b
    o.fix(piece("ultraschall", f, 0))
    o.geraet("tv", None, 0, -.172, 1.23, w=.45, h=.30)


def paravent(o, m="stoff_leinen", n=3, w=.55, hh=1.70):
    def f():
        b = MeshBuilder()
        x, y = -n * w * .47, 0
        for i in range(n):
            a = 20 * (-1) ** i
            c, s = math.cos(GRAD(a)), math.sin(GRAD(a))
            def teil(q):
                for p in ([(0, 0, .03), (0, 0, hh)], [(w, 0, .03), (w, 0, hh)], [(0, 0, hh), (w, 0, hh)], [(0, 0, .22), (w, 0, .22)]):
                    q.tube(p, .012, "edelstahl", 10)
                mo.cloth(q, lambda u, v: (.012 + u * (w - .024), .010 * math.sin(u * 28) * (1 - .5 * v), .24 + v * (hh - .26)), 36, 4, m)
                for xx in (0, w):
                    q.lathe([(.020, 0), (.020, .035)], xx, 0, "gummi", 10)
            an(b, teil, x, y, 0, rz=a)
            x, y = x + c * w, y + s * w
        return b
    o.fix(piece(f"paravent_{m}_{n}", f, 0))


def aktenschrank(o, w=.46, m="lack_weiss", n=4, hh=1.30):
    """Hängeregisterschrank, alle Laden beweglich."""
    d = .60
    o.fix(piece(f"aktenschrank_{w}_{m}", lambda: carcass(w, hh, d, m, shelves=(), plinth=.05), .001), -w / 2)
    a = (hh - .05) / n

    def lade_():
        b = schublade(w, a, d, m, True)
        b.box(w / 2 - .05, -.021, a - .10, w / 2 + .05, -.019, a - .06, "papier")
        r = random.Random(1)
        for i in range(14):
            y = .03 + i * .034
            b.box(.045, y, .035, w - .045, y + .018, a - .09, ("k_senf", "k_nebel", "k_taube", "k_ziegel_hell")[i % 4])
        return b
    for i in range(n):
        o.move(piece(f"aktenlade_{w}_{m}_{n}", lade_, .001), -w / 2, -d, .05 + i * a, ("zug", 44))


def monitorarm(o):
    pass


# ---- Zahnarzt ------------------------------------------------------------------------------------------------
def zahnarztstuhl(o, m="lack_petrol"):
    """Behandlungseinheit: Patientenstuhl (Füße -y, Kopf +y), Instrumententisch, Speifontäne, Leuchte an Gelenkarmen."""
    def f():
        b = MeshBuilder()
        b.prism(ki.rrect(-.30, -.55, .30, .35, .10, 6), [], 0, .035, plan(), "lack_grau")
        loft(b, [[(p[0], p[1], z) for p in ki.rrect(-q, -.30 - q * .6, q, .02 + q * .4, .06, 5)] for q, z in ((.20, .035), (.17, .09), (.15, .28), (.21, .34), (.22, .37))], "lack_weiss")
        def bogen(profil, breite, dicke, mat):                # gepolsterte Fläche entlang einer Linie in der yz-Ebene
            P = ki.smooth([(y, z, 0) for y, z in profil], 6)
            n = len(P)
            ringe = []
            for i, p in enumerate(P):
                t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
                nn = Vector((-t.y, t.x, 0))
                u = i / (n - 1)
                w = breite(u) / 2 * min(1, .72 + 6 * min(u, 1 - u))
                e_ = min(1, .45 + 9 * min(u, 1 - u))
                d = dicke / 2 * e_
                r = []
                for k in range(20):
                    a = TAU * k / 20
                    c, s = math.cos(a), math.sin(a)
                    x = w * math.copysign(abs(c) ** .45, c)
                    h_ = d * math.copysign(abs(s) ** .7, s) + (.022 * (abs(x) / w) ** 3 if s > 0 else 0)
                    r.append((x, p.x + nn.x * h_, p.y + nn.y * h_))
                ringe.append(r)
            loft(b, ringe, mat)
        bogen([(-1.02, .335), (-.92, .375), (-.62, .430), (-.36, .470)], lambda u: .36 + .10 * u, .085, m)
        bogen([(-.40, .475), (-.20, .480), (.02, .470), (.14, .490)], lambda u: .50 + .02 * u, .12, m)
        bogen([(.08, .505), (.24, .590), (.48, .700), (.76, .820)], lambda u: .52 + .06 * math.sin(u * 3) - .16 * u * u, .10, m)
        b.prism([(-1.0, .28), (-.36, .39), (.12, .40), (.74, .74), (.72, .78), (.10, .455), (-.36, .43), (-1.0, .32)], [], -.13, .13, side(), "lack_weiss")
        b.box(-.030, .74, .770, .030, .92, .800, "edelstahl")
        an(b, lambda q: polster(q, -.14, -.10, -.03, .14, .10, .045, .035, m, .010), 0, .905, .872, rx=26)
        for s in (-1, 1):                                     # Armlehnen
            b.tube(ki.fein([(s * .24, .04, .42), (s * .325, .04, .44), (s * .335, .04, .60)], 4), .016, "edelstahl", 10)
            polster(b, s * .335 - .035, -.26, .60, s * .335 + .035, .12, .64, .018, m)
        b.box(-.05, -.62, .12, .05, -.52, .16, "lack_schwarz") if False else None
        # Fußanlasser
        b.prism(ki.rrect(.42, -.62, .66, -.40, .06, 5), [], 0, .05, plan(), "lack_grau")
        b.tube([(.44, -.60, .07), (.64, -.42, .07)], .010, "edelstahl", 8)
        b.tube([(.54, -.51, .05), (.54, -.51, .075)], .020, "lack_schwarz", 12)
        # Wassereinheit rechts mit Speischale
        polster(b, .44, .10, .0, .72, .46, .92, .05, "lack_weiss")
        b.lathe([(.05, .92), (.09, .94), (.135, .99), (.14, 1.0), (.132, 1.0), (.08, .955), (.02, .945)], .56, .24, "porzellan", 30)
        b.tube(ki.fein([(.66, .32, .92), (.66, .32, 1.10), (.64, .30, 1.14), (.60, .27, 1.12)], 4), .008, "edelstahl", 8)
        b.tube(ki.fein([(.68, .20, .92), (.68, .20, 1.06), (.67, .17, 1.09), (.665, .14, 1.07)], 4), .007, "edelstahl", 8)
        b.lathe([(.026, .92), (.030, .925), (.036, 1.0), (.034, 1.0), (.028, .93)], .665, .14, "papier", 16)
        # Säule der Leuchte
        b.tube([(.58, .40, .90), (.58, .40, 1.92)], .026, "lack_weiss", 16)
        b.lathe([(.035, 1.90), (.035, 1.96), (.026, 1.975)], .58, .40, "lack_grau", 18)
        # Säule des Instrumententischs links
        b.tube([(-.20, -.30, .20), (-.52, -.30, .20), (-.52, -.30, .30)], .035, "lack_weiss", 14)
        b.tube([(-.52, -.30, .26), (-.52, -.30, .86)], .026, "lack_weiss", 14)
        return b
    o.fix(piece(f"zahnarztstuhl_{m}", f, 0))

    def leuchte():
        b = MeshBuilder()
        b.tube([(0, 0, 0), (-.06, -.30, .03), (-.12, -.60, .03)], .018, "lack_weiss", 12)
        b.lathe([(.030, -.03), (.030, .06)], -.12, -.60, "lack_grau", 16)
        b.tube([(-.12, -.60, .03), (-.38, -.42, -.02), (-.58, -.24, -.10)], .015, "lack_weiss", 12)
        ki.ball(b, -.58, -.24, -.11, .026, .026, .026, "lack_grau", 14)
        def kopf(q):
            polster(q, -.15, -.085, 0, .15, .085, .085, .035, "lack_weiss")
            q.box(-.125, -.062, -.004, .125, .062, .002, "leuchtweiss")
            for s in (-1, 1):
                q.tube(ki.fein([(s * .15, 0, .04), (s * .20, 0, .03), (s * .20, 0, -.05)], 3), .010, "k_taube", 8)
        an(b, kopf, -.58, -.24, -.225, rx=-12)
        b.tube([(-.58, -.24, -.10), (-.58, -.24, -.15)], .012, "lack_weiss", 10)
        return b

    def tisch_():
        b = MeshBuilder()
        b.tube([(0, 0, 0), (0, -.02, .04), (.14, -.16, .06)], .018, "lack_weiss", 12)
        polster(b, -.10, -.42, .055, .36, -.12, .115, .025, "lack_weiss")
        b.prism(ki.rrect(-.08, -.31, .34, -.14, .02, 3), [], .115, .121, plan(), "edelstahl")
        for i in range(7):                                    # Besteck auf dem Tray
            x = -.04 + i * .045
            b.tube([(x, -.29, .125), (x + .004, -.17, .125)], .0032, "edelstahl", 6)
            b.tube([(x + .004, -.17, .125), (x + .009, -.158, .131)], .0018, "edelstahl", 5)
        scheibe(b, .011, .002, "spiegel", -.031, -.152, .127, n=12)
        b.lathe([(.030, .1215), (.034, .150), (.031, .150), (.028, .125)], .30, -.18, "edelstahl", 16)
        for i in range(5):                                    # Handstücke mit Schläuchen
            x = -.05 + i * .085
            b.tube([(x, -.42, .10), (x, -.455, .135)], .015, "lack_grau", 10)
            b.tube(ki.fein([(x, -.39, .140), (x, -.46, .165), (x, -.52, .150)], 3), .009, ("edelstahl", "messing", "edelstahl", "lack_grau", "edelstahl")[i], 10)
            b.tube(ki.fein([(x, -.41, .06), (x, -.47, -.12), (x + .01, -.44, -.30), (x + .01, -.32, -.24), (x, -.28, .06)], 5), .0055, "k_taube", 6)
        b.tube([(-.10, -.40, .09), (-.10, -.52, .09)], .009, "edelstahl", 8) if False else None
        return b
    n = o.move(piece("op_leuchte", leuchte, 0), .58, .40, 1.93, ("dreh", -42))
    o.move(piece("instrumententisch", tisch_, 0), -.52, -.30, .85, ("dreh", -48))
    k = o.move(piece("wassertaste", _druecker, 0), .53, .10, .82, ("kipp", 6))
    o.geraet("wasser", k, .60, .27, 1.115, l=.165)


def roentgenbild(o, z=1.60):
    """Leuchtkasten mit Panoramaaufnahme eines Gebisses."""
    def f():
        b, r = MeshBuilder(), random.Random(9)
        b.box(-.42, -.045, z - .25, .42, 0, z + .25, "lack_weiss")
        b.box(-.39, -.047, z - .22, .39, -.045, z + .22, "leuchtweiss")
        def film(q):
            q.box(-.33, -.17, 0, .33, .17, .0006, "lack_schwarz")
            def fl(p, m, zz):
                q.face([(*a, zz) for a in p], m, False, True)
            for seite in (1, -1):                             # Kieferknochen
                p = [(-.30 + .60 * k / 20, seite * (.028 + .085 * (1 - ((k - 10) / 10) ** 2) ** .5 + .03) - .012 + .05 * ((k - 10) / 10) ** 2) for k in range(21)]
                u = [(-.30 + .60 * k / 20, -.012 + .05 * ((k - 10) / 10) ** 2) for k in range(21)]
                for a, c, d, e_ in zip(p, p[1:], u[1:], u):
                    fl([a, c, d, e_][::-1 if seite > 0 else 1], "k_grau", .0009)
                for k in range(16):
                    t = (k - 7.5) / 7.5
                    x = t * .245
                    y = -.012 + .05 * t * t + seite * .004
                    w = .0105 if abs(t) < .45 else .0145
                    l = .058 + .012 * (abs(abs(t) - .35) < .08) - .010 * abs(t)
                    kr = [(x - w * .85, y), (x + w * .85, y), (x + w, y + seite * .020), (x + w * .55, y + seite * l), (x, y + seite * (l + .004)), (x - w * .55, y + seite * l), (x - w, y + seite * .020)]
                    fl(kr if seite > 0 else kr[::-1], "lack_weiss" if k % 7 != 3 else "papier", .0012)
                    fl([(x - .002, y + seite * .018), (x + .002, y + seite * .018), (x + .001, y + seite * l * .85), (x - .001, y + seite * l * .85)][::seite], "k_grau", .0015)
        an(b, film, 0, -.0475, z, 90)
        for s in (-1, 1):
            b.box(s * .25 - .02, -.053, z + .165, s * .25 + .02, -.047, z + .20, "edelstahl")
        return b
    o.fix(piece(f"roentgenbild_{z}", f, 0), solid=False)


def roentgenarm(o, z=1.55):
    """Wandröntgen: Scherenarm mit Strahler, schwenkbar."""
    def f():
        b = MeshBuilder()
        b.box(-.10, -.10, z - .16, .10, 0, z + .16, "lack_weiss")
        b.box(-.07, -.104, z + .02, .07, -.10, z + .11, "leuchtgruen")
        for i in range(3):
            b.box(-.06 + i * .045, -.106, z - .08, -.03 + i * .045, -.10, z - .05, "k_taube")
        return b

    def arm():
        b = MeshBuilder()
        b.lathe([(.035, -.05), (.035, .05)], 0, 0, "lack_grau", 18)
        b.box(-.022, -.42, -.03, .022, .0, .03, "lack_weiss")
        b.lathe([(.032, -.06), (.032, .06)], 0, -.42, "lack_grau", 18)
        b.tube([(0, -.42, .05), (.30, -.46, .22)], .017, "lack_weiss", 12)
        b.tube([(.30, -.46, .22), (.52, -.40, .0)], .017, "lack_weiss", 12)
        for p in ((.30, -.46, .22), (.52, -.40, .0)):
            ki.ball(b, *p, .030, .030, .030, "lack_grau", 14)
        an(b, lambda q: (polster(q, -.07, -.07, -.10, .07, .07, .08, .04, "lack_weiss"), q.lathe([(.032, -.30), (.036, -.30), (.036, -.10), (.032, -.10)], 0, 0, "lack_grau", 20)), .52, -.40, -.05, rx=-30)
        return b
    o.fix(piece(f"roentgenwand_{z}", f, .003), solid=False)
    o.move(piece("roentgenarm", arm, 0), 0, -.14, z + .02, ("dreh", 55))


def gebiss(o, x, y, z, k=1.0):
    """Großes Kiefermodell; der Oberkiefer klappt auf."""
    def zaehne(b, oben):
        s_ = -1 if oben else 1
        n = 14
        for i in range(n):
            a = math.pi * (i + .5) / n
            cx, cy = .075 * math.cos(a), -.105 * math.sin(a) + .02
            r = .0095 if 4 <= i <= 9 else .0125
            for q, (zz, m) in enumerate(((0, "papier"),)):
                rg = [ellipse_ring(cx, cy, r * f1, r * (.62 if 4 <= i <= 9 else .95) * f1, s_ * h1 + (0 if oben else 0), 2.6, 12) for f1, h1 in ((.85, .018), (1.0, .026), (1.0, .036), (.72, .042))]
                rg = [[(cx + (p[0] - cx) * math.sin(a) - (p[1] - cy) * -math.cos(a), cy + (p[0] - cx) * -math.cos(a) * (1) + (p[1] - cy) * math.sin(a), p[2]) for p in g] for g in rg]
                loft(b, rg, "papier")
        ring = []
        for zz, d in ((0, .020), (.006, .024), (.018, .021), (.024, .012)):
            aus = [((.075 + d) * math.cos(math.pi * i / 20), -(.105 + d) * math.sin(math.pi * i / 20) + .02, s_ * zz) for i in range(21)]
            inn = [((.075 - d) * math.cos(math.pi * i / 20), -(.105 - d) * math.sin(math.pi * i / 20) + .02, s_ * zz) for i in range(20, -1, -1)]
            ring.append(aus + inn)
        loft(b, ring, "lack_rosa")

    def unten():
        q = MeshBuilder()
        zaehne(q, False)
        q.box(-.09, .015, -.004, .09, .045, .012, "edelstahl")
        b = MeshBuilder()
        b.add(q, Matrix.Scale(k, 4))
        return b

    def oben_():
        q = MeshBuilder()
        zaehne(q, True)
        q.v = [(p[0], p[1] - .045, p[2] + .078) for p in q.v]
        q.box(-.09, -.030, .055, .09, 0, .075, "edelstahl")
        b = MeshBuilder()
        b.add(q, Matrix.Scale(k, 4) @ T3(rx=-22))
        return b
    o.fix(piece(f"gebiss_u_{k}", unten, 0), x, y, z + .001, solid=False)
    o.move(piece(f"gebiss_o_{k}", oben_, 0), x, y + .045 * k, z + .008 * k, ("kipp", 20))


def autoklav(o, x, y, z):
    """Sterilisator mit runder Tür."""
    def f():
        b = MeshBuilder()
        c = [(-.05 + .125 * math.cos(TAU * k / 28), .19 + .125 * math.sin(TAU * k / 28)) for k in range(28)]
        b.prism(ki.rrect(-.24, .015, .24, .40, .025, 4), [c], 0, .46, front(), "lack_weiss", "lack_weiss", "edelstahl")
        b.box(.10, -.464, .06, .22, -.46, .35, "lack_grau")
        b.box(.115, -.466, .26, .205, -.463, .33, "leuchtgruen")
        for i in range(4):
            scheibe(b, .010, .005, ("lack_rot", "lack_weiss", "lack_weiss", "k_taube")[i], .16, -.464, .22 - i * .04, 90, n=12)
        for zz in (.12, .19, .26):
            b.box(-.05 - .10, -.42, zz, -.05 + .10, -.05, zz + .004, "edelstahl")
            for i in range(4):
                b.tube([(-.12 + i * .045, -.38, zz + .010), (-.12 + i * .045, -.16, zz + .010)], .004, "edelstahl", 6)
        b.box(-.18, -.03, .06, .08, -.01, .32, "edelstahl")
        return b

    def tuer():
        b = MeshBuilder()
        an(b, lambda q: q.lathe([(.001, 0), (.135, 0), (.140, .010), (.132, .032), (.07, .044), (.001, .046)], 0, 0, "lack_weiss", 30), .14, 0, 0, 90)
        b.tube([(.22, -.03, -.05), (.235, -.065, -.05), (.235, -.065, .05), (.22, -.03, .05)], .008, "k_taube", 8)
        return b
    o.fix(piece("autoklav", f, 0), x, y, z, solid=False)
    o.move(piece("autoklavtuer", tuer, 0), x - .19, y - .462, z + .19, ("dreh", -100))


# ==== Fitness =================================================================================================
def laufband(o):
    """Laufband, Bug bei -y. Mitte im Ursprung, 0,82 × 1,75 m; Starttaste mit Motorgeräusch, Bildschirm."""
    def f():
        b = MeshBuilder()
        b.box(-.27, -.62, .10, .27, .84, .150, "lack_schwarz")
        polster(b, -.235, -.64, .150, .235, .85, .165, .007, "gummi")
        for i in range(9):
            linie(b, -.05, .60 - i * .14, .05, .60 - i * .14, .012, "lack_grau", .1658)
        for s in (-1, 1):
            b.prism([(-.60, .085), (.86, .085), (.86, .150), (.80, .178), (-.60, .178)], [], s * .325 - .065, s * .325 + .065, side(), "lack_grau")
            b.box(s * .325 - .045, -.50, .178, s * .325 + .045, .78, .182, "gummi")
            b.prism([(-.86, .06), (-.62, .06), (-.50, 1.22), (-.62, 1.26), (-.72, 1.18)], [], s * .355 - .022, s * .355 + .022, side(), "lack_anthrazit")
            b.tube(ki.fein([(s * .355, -.60, 1.18), (s * .37, -.40, 1.06), (s * .37, -.05, .98), (s * .37, .02, .94)], 4), .020, "gummi", 12)
            for y in (-.78, .80):
                b.lathe([(.030, 0), (.030, .085)], s * .33, y, "gummi", 12)
        polster(b, -.36, -.90, .05, .36, -.56, .235, .045, "lack_grau")
        an(b, lambda q: (polster(q, -.40, -.05, -.18, .40, .05, .18, .035, "lack_anthrazit"), [scheibe(q, .024, .006, m, x, .050, -.10, -90, n=18) for x, m in ((-.20, "k_taube"), (.20, "k_taube"), (-.28, "lack_grau"), (.28, "lack_grau"))]), 0, -.66, 1.32, rx=18)
        b.tube([(-.36, -.52, 1.06), (.36, -.52, 1.06)], .018, "gummi", 12)
        return b
    o.fix(piece("laufband", f, 0))
    q = o.neu(0, 0, 0, math.pi)
    q.geraet("tv", None, 0, .575, 1.40, w=.44, h=.24) if False else None

    def taste():
        b = MeshBuilder()
        an(b, lambda q_: scheibe(q_, .034, .012, "lack_rot", 0, 0, 0, -90, n=20), rx=18)
        return b
    n = o.move(piece("laufbandtaste", taste, 0), 0, -.582, 1.240, ("kipp", 3))
    o.geraet("klang", n, 0, -.6, .3, datei="motor")

    def schirm():
        b = MeshBuilder()
        an(b, lambda q_: (q_.box(-.21, .050, -.04, .21, .054, .15, "lack_schwarz"), q_.box(-.19, .054, .07, .02, .0548, .13, "leuchtgruen"), [q_.box(.05 + i * .022, .054, -.02, .064 + i * .022, .0548, .02 + .02 * abs(math.sin(i * 1.3)) * 3, "leuchtschrift") for i in range(6)], q_.box(-.19, .054, -.02, .02, .0548, .05, "k_taube")), 0, -.66, 1.32, rx=18)
        return b
    o.fix(piece("laufbandschirm", schirm, 0), solid=False)


def ergometer(o):
    """Spinning-Rad, Lenker bei -y; das Schwungrad dreht sich auf E."""
    def f():
        b = MeshBuilder()
        for y in (-.52, .50):
            b.tube([(-.25, y, .035), (.25, y, .035)], .028, "lack_anthrazit", 12)
            for s in (-1, 1):
                ki.ball(b, s * .25, y, .035, .034, .034, .034, "gummi", 12)
        A = lambda *p, r=.026, m="lack_anthrazit": b.tube(ki.fein(p, 4) if len(p) > 2 else p, r, m, 12)
        A((0, -.52, .05), (0, -.10, .30), (0, .10, .32), (0, .50, .05))
        A((0, .10, .32), (0, .20, .66))
        A((0, -.02, .32), (0, -.26, .66), (0, -.33, .82))
        A((0, .20, .66), (0, .24, .88), r=.018, m="edelstahl")
        A((0, -.33, .80), (0, -.36, .98), r=.018, m="edelstahl")
        for s in (-1, 1):
            b.prism([(-.47, .36), (-.38, .36), (-.14, .60), (-.20, .62)], [], s * .045 - .008, s * .045 + .008, side(), "lack_anthrazit")
        rg = []                                               # Sattel
        for y, w, h_ in ((-.13, .018, .018), (-.05, .026, .024), (.04, .060, .030), (.11, .085, .034), (.15, .070, .024)):
            rg.append([(w * math.cos(TAU * k / 18), .24 + y, .915 + h_ * math.sin(TAU * k / 18)) for k in range(18)])
        loft(b, rg, "leder")
        b.tube(ki.fein([(-.20, -.52, 1.06), (-.20, -.42, 1.02), (-.12, -.36, .99), (.12, -.36, .99), (.20, -.42, 1.02), (.20, -.52, 1.06)], 4), .015, "gummi", 12)
        b.tube([(-.21, -.37, .99), (.21, -.37, .99)], .015, "gummi", 12)
        an(b, lambda q: (polster(q, -.07, -.012, -.05, .07, .012, .05, .010, "lack_schwarz"), q.box(-.055, .012, -.035, .055, .0135, .035, "leuchtgruen")), 0, -.40, 1.10, rx=28)
        an(b, lambda q: q.lathe([(.10, -.028), (.105, -.02), (.105, .02), (.10, .028)], 0, 0, "lack_rot", 30), .055, .04, .33, 0, 90)
        b.prism([(-.42, .38), (.06, .26), (.10, .40), (-.40, .45)], [], .040, .070, side(), "lack_rot")
        A((0, -.27, .70), (.05, -.28, .72), r=.010, m="lack_rot")
        for y, z in ((.27, .10), (-.30, .10)):
            pass
        b.tube([(.10, .20, .18), (.10, .27, .24)], .035, "gummi", 12)
        b.lathe([(.034, .10), (.036, .28), (.018, .31), (.018, .34)], -.075, -.17, "aquariumglas", 16)
        return b

    def rad():
        b = MeshBuilder()
        def r_(q):
            reif(q, [(.150, -.012), (.222, -.018), (.230, -.010), (.230, .010), (.222, .018), (.150, .012)], "edelstahl", n=48)
            q.lathe([(.030, -.030), (.034, -.02), (.034, .02), (.030, .030)], 0, 0, "lack_schwarz", 18)
            for i in range(5):
                an(q, lambda p: p.box(.03, -.016, -.007, .155, .016, .007, "lack_rot"), rz=72 * i)
        an(b, r_, 0, 0, 0, 0, 90)
        return b

    def kurbel():
        b = MeshBuilder()
        b.tube([(-.08, 0, 0), (.11, 0, 0)], .012, "edelstahl", 10)
        for s in (-1, 1):
            x = .110 if s > 0 else -.085
            b.tube([(x, 0, 0), (x, s * .10, s * .13)], .010, "edelstahl", 8)
            b.box(x + (0 if s > 0 else -.09), s * .10 - .045, s * .13 - .010, x + (.09 if s > 0 else 0), s * .10 + .045, s * .13 + .010, "lack_schwarz")
        return b
    o.fix(piece("ergometer", f, 0))
    n = o.move(piece("schwungrad", rad, 0), 0, -.42, .33, ("kipp", 360))
    o.geraet("klang", n, 0, -.4, .3, datei="motor")
    o.move(piece("kurbel", kurbel, 0), 0, .04, .33, ("kipp", 360))


def hantel(kg):
    """Sechskanthantel, liegt entlang x auf einer Fläche."""
    r = .034 + .0032 * kg
    l = .045 + .0042 * kg

    def f():
        b, h_ = MeshBuilder(), r * math.cos(math.pi / 6)
        for s in (-1, 1):
            ring = lambda q, x: [(x, q * math.cos(TAU * k / 6), h_ + q * math.sin(TAU * k / 6)) for k in range(6)]
            x0 = s * .062
            loft(b, [ring(r * .88, x0), ring(r, x0 + s * .006), ring(r, x0 + s * (l - .006)), ring(r * .88, x0 + s * l)], "gummi")
            scheibe(b, r * .55, .0012, "lack_grau", x0 + s * l - (0 if s > 0 else .0012), 0, h_, 0, 90, n=16)
        b.s = [False] * len(b.s)
        b.tube([(-.064, 0, h_), (-.03, 0, h_), (0, 0, h_), (.03, 0, h_), (.064, 0, h_)], .0145, "edelstahl", 12)
        return b
    return piece(f"hantel_{kg}", f, 0), r, l


def hantelregal(o, w=1.15):
    """Zweistöckige Ablage mit Hantelpaaren (greifbar)."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            b.box(s * w / 2 - .025, -.52, 0, s * w / 2 + .025, -.02, .05, "lack_anthrazit")
            b.box(s * w / 2 - .025, -.14, .05, s * w / 2 + .025, -.08, .80, "lack_anthrazit")
        for z, y in ((.36, -.48), (.68, -.42)):
            b.box(-w / 2, y, z, w / 2, y + .34, z + .018, "lack_anthrazit")
            b.box(-w / 2, y - .012, z, w / 2, y, z + .045, "lack_anthrazit")
            b.box(-w / 2, y + .34, z, w / 2, y + .352, z + .060, "lack_anthrazit")
        return b
    o.fix(piece(f"hantelregal_{w}", f, .002))
    for z, y, kgs in ((.698, -.25, (2, 2, 4, 4, 6, 6)), (.378, -.31, (8, 8, 10, 10, 12))):
        x = -w / 2 + .035
        for kg in kgs:
            me, r, l = hantel(kg)
            lose(o, me, x + r + .006, y, z, HALF, kg)
            x += 2 * r + .020


def kettlebell(o, x, y, kg, m="lack_rot"):
    r = .062 + .0028 * kg

    def f():
        b = MeshBuilder()
        b.lathe([(r * .62, 0), (r * .80, .006), (r, r * .75), (r * .97, r * 1.15), (r * .72, r * 1.62), (r * .30, r * 1.86), (.001, r * 1.9)], 0, 0, "lack_schwarz", 24)
        b.tube(ki.fein([(-r * .55, 0, r * 1.55), (-r * .72, 0, r * 2.2), (-r * .45, 0, r * 2.75), (r * .45, 0, r * 2.75), (r * .72, 0, r * 2.2), (r * .55, 0, r * 1.55)], 4), .015, "lack_schwarz", 12)
        reif(b, [(r * .99, r * .80), (r * 1.012, r * .82), (r * 1.012, r * 1.02), (r * .99, r * 1.04)], m, n=24)
        return b
    lose(o, piece(f"kettlebell_{kg}_{m}", f, 0), x, y, 0, .4, kg)


def hantelbank(o, m="lack_schwarz"):
    """Flachbank, Länge entlang y."""
    def f():
        b = MeshBuilder()
        polster(b, -.145, -.60, .40, .145, .12, .47, .025, m, .006)
        an(b, lambda q: polster(q, -.145, 0, 0, .145, .62, .07, .025, m, .006), 0, .135, .405, rx=28)
        b.box(-.03, -.52, .33, .03, .30, .39, "lack_anthrazit")
        b.tube([(0, .25, .34), (0, .52, .58)], .018, "lack_anthrazit", 10)
        for y in (-.48, .42):
            b.box(-.03, y - .03, .04, .03, y + .03, .36, "lack_anthrazit")
            b.box(-.25, y - .03, 0, .25, y + .03, .045, "lack_anthrazit")
        b.box(-.025, -.48, .10, .025, .42, .15, "lack_anthrazit")
        return b
    o.fix(piece("hantelbank_" + m, f, 0))


def boxsack(o, hh=2.5):
    """Boxsack an der Decke, schwingt auf E. Ursprung an der Decke."""
    def f():
        b = MeshBuilder()
        for k in range(4):
            a = TAU * k / 4 + .4
            c, s = math.cos(a), math.sin(a)
            n = 9
            for i in range(n):
                t = (i + .5) / n
                p = (.012 * c + .14 * c * t, .012 * s + .14 * s * t, -.08 - .32 * t)
                b.tube([(p[0] - .006 * s, p[1] + .006 * c, p[2] + .022), (p[0] - .006 * s, p[1] + .006 * c, p[2] - .022)], .003, "edelstahl", 5)
                b.tube([(p[0] + .006 * s, p[1] - .006 * c, p[2] + .022), (p[0] + .006 * s, p[1] - .006 * c, p[2] - .022)], .003, "edelstahl", 5)
        b.tube([(0, 0, 0), (0, 0, -.09)], .010, "edelstahl", 8)
        b.lathe([(.10, -1.52), (.155, -1.50), (.170, -1.44), (.170, -.46), (.160, -.41), (.10, -.395), (.001, -.395)], 0, 0, "leder", 32)
        for z in (-1.36, -.95, -.52):
            reif(b, [(.169, z), (.1735, z), (.1735, z + .05), (.169, z + .05)], "lack_schwarz", n=32)
        return b
    o.move(piece("boxsack", f, 0), 0, 0, 0, ("pendel", 14))
    o.fix(piece("boxsackhaken", lambda: (lambda b: (b.lathe([(.06, -.02), (.06, -.004), (.05, 0)], 0, 0, "lack_anthrazit", 20), b)[1])(MeshBuilder()), 0), solid=False)


def spiegelwand(o, w=2.2, hh=1.85, z=.30):
    def f():
        b = MeshBuilder()
        n = max(1, round(w / .75))
        for i in range(n):
            b.box(-w / 2 + i * w / n + .002, -.012, z, -w / 2 + (i + 1) * w / n - .002, -.002, z + hh, "spiegel")
        b.box(-w / 2, -.016, z - .015, w / 2, 0, z, "edelstahl")
        b.box(-w / 2, -.016, z + hh, w / 2, 0, z + hh + .015, "edelstahl")
        return b
    o.fix(piece(f"spiegelwand_{w}_{hh}", f, .001), solid=False)


def gymnastikball(o, x, y, m="k_taube", r=.30):
    def f():
        b = MeshBuilder()
        rg = [(r * math.cos(a), r * math.sin(a) + r * .97) for a in [-1.33 + (1.50 + 1.33) * i / 20 for i in range(21)]]
        rg = [(p[0], p[1] - (r * .97 - r * math.sin(1.33))) for p in rg]
        b.lathe(rg, 0, 0, m, 36)
        return b
    lose(o, piece(f"gymnastikball_{r}_{m}", f, 0), x, y, .001, 0, 1.2)


def waschtisch(o, w=.90, m="eiche"):
    """Moderner Waschtisch mit Aufsatzbecken, zwei Auszügen und Lichtspiegel."""
    def f():
        b, d = MeshBuilder(), .46
        b.box(-w / 2, -d, .42, -w / 2 + .02, 0, .80, m)
        b.box(w / 2 - .02, -d, .42, w / 2, 0, .80, m)
        b.box(-w / 2, -d, .40, w / 2, 0, .42, m)
        b.box(-w / 2 + .02, -.02, .42, w / 2 - .02, 0, .80, m)
        b.box(-w / 2 - .01, -d - .02, .80, w / 2 + .01, 0, .825, "marmor_dunkel")
        R = lambda x, y, z: ellipse_ring(0, -.24, x, y, z, 3.2, 40)
        loft(b, [R(.17, .11, .825), R(.21, .145, .86), R(.225, .16, .945), R(.226, .161, .95), R(.215, .150, .950), R(.205, .140, .93), R(.17, .11, .845), R(.03, .03, .838)], "porzellan")
        b.tube([(0, -.045, .825), (0, -.045, 1.10), (0, -.06, 1.12), (0, -.19, 1.115), (0, -.20, 1.10)], .012, "edelstahl", 12)
        b.lathe([(.020, .839), (.020, .842), (.002, .843)], 0, -.24, "edelstahl", 16)
        b.box(-w / 2 + .02, -.030, 1.20, w / 2 - .02, 0, 1.92, "lack_anthrazit")
        b.box(-w / 2 + .03, -.034, 1.21, w / 2 - .03, -.030, 1.91, "spiegel")
        for z0, z1 in ((1.23, 1.245), (1.875, 1.89)):
            b.box(-w / 2 + .06, -.036, z0, w / 2 - .06, -.034, z1, "leuchtweiss")
        return b
    o.fix(piece(f"waschtisch_{w}_{m}", f, 0), 0, -.013)
    o.move(piece(f"waschtischlade_{w}_{m}", lambda: schublade(w - .044, .375, .42, m, True), .001), -w / 2 + .022, -.475, .422, ("zug", 30))
    n = o.move(piece("hahn_stahl", _hebel_, 0), 0, -.058, 1.12, ("dreh", 60))
    o.geraet("wasser", n, 0, -.213, 1.10, l=.25)


# ==== Etagen ==================================================================================================
def schreiner2(E):
    """2. OG: Architekturbüro im Fabrikloft. Zeichentische am Stahlfenster, Stadtmodell in der Mitte, Modellwerkstatt in der Kammer."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas", "lack_anthrazit"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", "glas", "lack_anthrazit"), E.tuer(4.72, "+", "-", "tuer", "lack_anthrazit"))
    E.wand("u", B - .02, 7.44, Y1)
    E.wand("y", 9.75, B + .12, U, E.tuer(4.50, "+", "-", "tuer", "lack_anthrazit"))
    # Atelier
    R = E.raum("atelier", 0, T, U, 7.30, "wand_weiss", "boden_beton", stuck=0, vorhang=None, waende=dict(B="ziegel_rot", S="ziegel_rot"))
    R.lampe("caged_hanging_light", 3.05, 3.62, 1.6, 7.0, .85)
    R.lampe("caged_hanging_light", 1.35, 6.1, 1.1, 5.5, .85)
    R.lampe("hanging_industrial_lamp", 1.4, 1.75, 1.0, 5.0, 1.45)
    R.lampe("hanging_industrial_lamp", 4.5, 1.75, 1.0, 5.0, 1.45)
    R.lampe("modern_ceiling_lamp_01", 4.9, 6.35, .8, 4.0)
    for y in (2.35, 5.05):
        stahltraeger(R.frei(U / 2, y, "S", E.hoehe - .008), U - .02)
    luftkanal(R.frei(2.95, 4.45, "S", E.hoehe - .22), 5.7, .12)
    for u, a, s in ((1.42, "grundriss", 3), (4.45, "schnitt", 4)):
        zeichentisch(R.frei(u, 1.30, "N"), a, s)
        o = R.frei(u, 2.15, "S")
        o.p("metal_stool_01", .05, 0, 0, 20, mass=5.0, scale=.86)
    o = R.frei(2.92, .98, "N")                                # Rollcontainer zwischen den Zeichentischen
    tisch(o, .62, .50, .74, "eiche", "lack_anthrazit", True)
    o.p("industrial_pipe_lamp", .12, .05, .742, -150, an="licht", lz=.30, ly=.06, energie=.7, reichweite=3.0, hell=True, solid=False)
    o.p("stationery_supplies", -.16, .02, .742, 20, only=["pencilcup"], mass=.3)
    o = R.frei(3.0, 3.62, "S")                                # Stadtmodell
    tisch(o, 1.90, 1.20, .80, "eiche", "lack_anthrazit", True)
    o.fix(piece("stadtmodell", stadtmodell, 0), 0, 0, .801)
    o = R.an("B", 3.40)                                       # Planschrank an der Ziegelwand
    x, y, z = o.at(-.625)
    mo.set_plan_chest(o.H, x, y, z, o.rot)
    lose(o, piece("baukoerper_0", lambda: baukoerper(0), .001), -.40, -.28, .917, .2, .6)
    lose(o, piece("baukoerper_1", lambda: baukoerper(1), .001), .38, -.42, .917, -.3, .4)
    o.p("magnifying_glass_01", .02, -.55, .917, 0, solid=False) if False else None
    lose(o, piece("dreikant", _dreikant, 0), .0, -.62, .917, .1, .2)
    planrollen(o, -.92, -.22, 0, 7, 2)
    for x, a, w, hh, s in ((-.42, "ansicht", .84, .60, 1), (.46, "lageplan", .78, .60, 2)):
        blatt(o, a, w, hh, x, 1.72, s)
    o = R.an("N", 1.28)                                       # Arbeitsplätze
    tisch(o.neu(0, -.40), 2.40, .78, .74, "eiche", "lack_anthrazit", True)
    for x in (-.60, .60):
        rechner(o, x, -.24, .742)
        buerostuhl(o, ("leder", "stoff_taube")[x > 0], x - .04, -1.24, math.pi + (.25 if x > 0 else -.25))
    o.p("modified_thermos", 0, -.22, .742, 40, mass=.5, scale=.8)
    papiere(o, .02, -.55, .742, 5, 3, .16, .10)
    blatt(o, "ansicht", 1.05, .74, -.58, 1.85, 5)
    blatt(o, "schnitt", 1.05, .74, .58, 1.85, 6)
    o = R.an("F", 2.55)                                       # Musterwand
    o.p("modern_wooden_cabinet", 0, -.27, 0, scale=.88)
    materialwand(o, 1.9, 1.05, 1.62)
    for i, (m, x, y) in enumerate((("marmor", -.80, -.25), ("ziegel_rot", -.62, -.32), ("eiche_dunkel", -.50, -.20), ("messing", .18, -.30), ("boden_terrazzo", .34, -.22), ("k_ziegel", .47, -.34))):
        lose(o, musterplatte(m, *((.12, .12), (.22, .10), (.15, .15))[i % 3]), x, y, .604 if False else .60, i * .3, .4)
    o = R.frei(U - .98, 5.22, "N")                            # Windfang aus Stahl und Glas
    stahlglas(o, 1.90, 2.60)
    raumtext(o, "STUDIO 48", .13, 0, -.026, 1.62, "lack_weiss", "PoiretOne")
    sc_bank(R.frei(U - 1.02, 5.50, "N"), 1.4)
    o = R.an("F", 5.62)
    garderobe(o, .60, 2, 2)
    buecherregal(R.an("B", 5.72), 1.35, 2.45, "lack_anthrazit")
    R.an("B", 2.40).p("potted_plant_01", 0, -.42, 0, 30)
    # Modellwerkstatt
    R = E.raum("werkstatt", K0, T, K1, 5.86, "wand_weiss", "dielen", stuck=0, vorhang=None, waende=dict(S="ziegel_rot"))
    R.lampe("hanging_industrial_lamp", K0 + 1.6, 1.9, 1.3, 5.5, 1.45)
    R.lampe("hanging_industrial_lamp", K0 + 1.3, 4.4, 1.1, 5.0, 1.45)
    o = R.an("F", 2.05)
    o.fix(piece("werkbank_2.2", lambda: la.workbench(2.2, .72), .004), -1.10)
    schneidematte(o, -.35, -.38, .871)
    lose(o, piece("baukoerper_3", lambda: baukoerper(3), .0008), -.38, -.38, .876, .3, .3)
    styroschneider(o, .55, -.36, .871)
    o.p("spray_paint_bottles", .98, -.18, .871, 0, mass=.3)
    o.p("industrial_pipe_lamp", -.88, -.18, .871, 30, an="licht", lz=.30, ly=.06, energie=.7, reichweite=3.0, hell=True, solid=False)
    o.p("wooden_hammer_01", .05, -.16, .885, 0, mode="floor", solid=False) if False else None
    lochwand(o, 1.5, .62, 1.62)
    o.p("wooden_stool_01", -.3, -1.0, 0, 15, mass=3.0, scale=1.12)
    o = R.an("F", 4.45)
    teile_modellregal(o)
    o = R.an("N", K0 + 1.75)
    o.p("metal_tool_chest", 0, -.24, 0, 0)
    blatt(o, "schnitt", 1.05, .74, 0, 1.70, 11)
    o = R.an("B", 1.55)
    o.p("cardboard_box_01", -.35, -.30, 0, 8, mass=2.0)
    o.p("cardboard_box_01", .22, -.30, 0, -6, mass=2.0, scale=.9)
    platten(R.an("B", 2.65))
    blatt(R.an("B", 1.9), "grundriss", 1.05, .74, 0, 1.75, 8)
    # Besprechung
    R = E.raum("besprechung", 0, 7.44, B - .02, Y1, "wand_weiss", "dielen", stuck=0, vorhang=None, waende=dict(B="ziegel_rot"))
    R.lampe("caged_hanging_light", 1.62, 8.95, 1.1, 5.5, .85)
    R.lampe("caged_hanging_light", 1.62, 10.15, 1.1, 5.5, .85)
    o = R.frei(1.62, 9.55, "F")
    tisch(o, 2.30, 1.0, .75, "eiche", "lack_anthrazit", True)
    for x in (-.75, 0, .75):
        for s in (-1, 1):
            schalenstuhl(o, ("lack_weiss", "k_senf", "lack_weiss")[round(x / .75) + 1], x + .02 * s, s * .74, (0 if s > 0 else math.pi) + .06 * x * s)
    planauf(o, -.42, .02, .752)
    lose(o, piece("baukoerper_2", lambda: baukoerper(2), .001), .55, .06, .752, .2, .6)
    o.p("jug_01", .85, -.12, .752, 200, mass=.8, scale=.9)
    whiteboard(R.an("B", 9.55), 1.8, 1.05, 1.55)
    fernseher(R.an("S", 1.45), 1.35, wandhoch=1.55)
    o = R.an("F", 10.1)
    o.p("WoodenTable_03", 0, -.30, 0)
    o.p("ceramic_vase_03", .45, -.28, .832, 20, mass=1.0)
    o.p("tea_set_01", -.38, -.32, .832, 0, only=["teapot_01", "teapot_01_lid"], mass=.6)
    for x in (-.12, .06):
        o.p("tea_set_01", x, -.32, .832, x * 300, only=["cup_small_01"], mass=.2)
    blatt(o, "lageplan", 1.00, .72, 0, 1.68, 9)
    R.an("N", .42).p("potted_plant_02", 0, -.40, 0, 0)
    # Teeküche und WC
    R = E.raum("teekueche", B + .12, 7.44, U, 9.75, "wand_weiss", "boden_schach", stuck=0, waende=dict(F="wand_weiss"))
    R.lampe(u=4.75, y=8.6, energie=1.0, reichweite=4.0)
    o = R.an("F", 7.52)
    zeile(o, [(.60, "l"), (.60, "spuele"), (.60, "lade"), (.38, "r")], "k_salbei_dunkel", "eiche", "fliesen", [(0, .60, "l"), (.60, .60, "r"), (1.20, .60, "l"), (1.80, .38, "r")])
    espresso(o, 1.58, -.12, .898)
    o.p("vintage_electric_kettle", .24, -.30, .898, 30, mass=1.0, scale=.9)
    o.p("wooden_bowl_01", 2.02, -.32, .898, 0, mass=.5, scale=.9)
    o.p("food_apple_01", 2.00, -.30, .935, 0, mass=.15, scale=.8)
    R.an("B", 9.0).p("korean_fire_extinguisher_01", 0, -.20, 0, 0, scale=.9)
    pinnwand(R.an("B", 8.95), .80, .60, 1.62, 4)
    R = E.raum("wc", B + .12, 9.89, U, Y1, "wand_weiss", "boden_schach", kachel=("fliesen", 1.45), stuck=0, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=.9, reichweite=3.5)
    wc(R.an("N", 5.05))
    waschbecken(R.an("F", 10.5))
    handtuch(R.an("B", 11.05), "stoff_salbei", .45)


def _dreikant():
    b = MeshBuilder()
    b.prism([(-.012, 0), (.012, 0), (0, .020)], [], -.15, .15, side(), "lack_weiss")
    return b


def sc_bank(o, l=1.4):
    o.fix(piece(f"bank_{l}", lambda: sc.bench(l, .45, .32, "eiche", "schmiedeeisen"), .003))


def buecherregal(o, w, hh, m, seed=3):
    """Büroregal: Ordner unten, Bücher und Arbeitsmodelle oben."""
    q = o.neu(-w / 2)
    n = 6
    q.fix(piece(f"wandregal_{w}_{hh}_{m}_{n}", lambda: la.wall_shelf(w, hh, .32, m, n, .08, False), .002))
    zz = la.levels(hh, n, .08)
    felder = max(1, round(w / 1.05))
    p = (w - .028) / felder
    for j, z in enumerate(zz):
        for i in range(felder):
            x0, frei_ = i * p + .036, p - .04
            if j < 4 and (i + j) % 3 != 2:
                k = int(frei_ / .078)
                ordner(q, k - (j % 2), x0, -.02, z + .001, seed + j * 7 + i)
            elif j == 5 and i == 0:
                q.fix(piece("baukoerper_2", lambda: baukoerper(2), .001), x0 + .15, -.16, z + .001, .3, solid=False)
                q.fix(piece("baukoerper_1", lambda: baukoerper(1), .001), x0 + .42, -.16, z + .001, -.2, solid=False)
            else:
                x = x0
                while x + .285 < x0 + frei_:
                    q.p("book_encyclopedia_set_01", x + .155, -.16, z + .002, 0, solid=False, scale=.92)
                    x += .285


def schneidematte(o, x, y, z):
    def f():
        b = MeshBuilder()
        b.box(-.30, -.22, 0, .30, .22, .003, "lack_petrol")
        for i in range(13):
            linie(b, -.28 + i * .28 / 6, -.20, -.28 + i * .28 / 6, .20, .0008, "k_nebel", .0036)
        for i in range(9):
            linie(b, -.28, -.20 + i * .05, .28, -.20 + i * .05, .0008, "k_nebel", .0036)
        b.box(-.26, .125, .003, .24, .155, .005, "edelstahl")
        an(b, lambda q: (q.box(-.055, -.007, 0, .045, .007, .012, "lack_gelb"), q.prism([(.045, -.005), (.085, .005), (.045, .005)], [], .005, .006, plan(), "edelstahl")), .20, -.12, .003, rz=35)
        return b
    o.fix(piece("schneidematte", f, .0004), x, y, z, solid=False)


def styroschneider(o, x, y, z):
    """Heißdrahtschneider für Modellschaum."""
    def f():
        b = MeshBuilder()
        b.box(-.24, -.20, 0, .24, .20, .055, "k_senf")
        b.box(-.25, -.21, .055, .25, .21, .062, "lack_weiss")
        b.tube(ki.fein([(.0, .19, .05), (.0, .19, .34), (.0, .16, .38), (.0, .0, .385)], 5), .011, "edelstahl", 10)
        b.tube([(0, 0, .385), (0, 0, .06)], .0009, "messing", 4)
        b.box(-.20, .05, .062, .20, .08, .085, "edelstahl")
        b.lathe([(.022, 0), (.022, .015), (.016, .018)], .16, -.10, "lack_schwarz", 16) if False else scheibe(b, .018, .02, "lack_schwarz", .16, -.20, .028, 90)
        b.box(-.20, -.12, .062, -.06, .02, .13, "stoff_weiss")
        b.box(-.17, -.10, .13, -.09, 0, .17, "stoff_weiss")
        return b
    o.fix(piece("styroschneider", f, .0015), x, y, z, solid=False)


def lochwand(o, w, hh, z):
    """Lochplatte mit Zangen, Sägen und Winkeln."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.018, z - hh / 2, w / 2, -.006, z + hh / 2, "k_nebel")
        for i in range(int(w / .05)):
            for j in range(int(hh / .05)):
                a, c = -w / 2 + .025 + i * .05, z - hh / 2 + .03 + j * .05
                b.face([(a - .003, -.0186, c - .003), (a + .003, -.0186, c - .003), (a + .003, -.0186, c + .003), (a - .003, -.0186, c + .003)], "lack_schwarz", False, True)
        def haken(x, zz):
            b.tube([(x, -.018, zz), (x, -.045, zz), (x, -.048, zz + .012)], .003, "edelstahl", 6)
        for i in range(5):                                    # Schraubendreher nach Größe
            x, l = -w / 2 + .10 + i * .055, .12 + i * .018
            haken(x, z + .20)
            b.tube([(x, -.034, z + .19), (x, -.034, z + .10)], .012, ("lack_rot", "lack_gelb")[i % 2], 10)
            b.tube([(x, -.034, z + .10), (x, -.034, z + .10 - l)], .0035, "edelstahl", 6)
        for x, m in ((-.28, "lack_rot"), (-.16, "lack_blau"), (-.04, "gummi")):   # Zangen
            haken(x, z + .17)
            for s in (-1, 1):
                b.tube(ki.fein([(x + s * .004, -.034, z + .20), (x + s * .010, -.034, z + .15), (x + s * .030, -.034, z + .08), (x + s * .022, -.034, z + .0)], 4), .007, m, 8)
                b.box(x + s * .001, -.040, z + .19, x + s * .013, -.028, z + .245, "edelstahl")
        an(b, lambda q: q.prism([(0, 0), (.24, 0), (.24, .035), (.035, .035), (.035, .16), (0, .16)], [], 0, .003, plan(), "edelstahl"), .12, -.024, z + .02, 90)
        haken(.14, z + .165)
        an(b, lambda q: (q.prism([(0, 0), (.30, .02), (.30, .035), (0, .09)], [], 0, .0015, plan(), "edelstahl"), q.box(-.10, .0, -.008, 0, .095, .010, "eiche_dunkel")), .50, -.030, z + .13, 90, 0, 0)
        haken(.50, z + .20)
        b.box(-w / 2 + .05, -.14, z - .22, w / 2 - .05, -.018, z - .208, "kiefer")
        r = random.Random(4)
        for i in range(8):                                    # Dosen mit Pinseln, Stiften und Leim
            x = -w / 2 + .14 + i * (w - .28) / 7
            m = ("lack_weiss", "k_senf", "k_taube", "k_ziegel", "lack_weiss", "lack_schwarz", "k_salbei", "k_senf")[i]
            b.lathe([(.032, z - .208), (.034, z - .205), (.034, z - .11), (.031, z - .11), (.030, z - .20)], x, -.08, m, 16)
            for k in range(4):
                a = r.uniform(0, TAU)
                b.tube([(x + .012 * math.cos(a), -.08 + .012 * math.sin(a), z - .20), (x + .028 * math.cos(a), -.08 + .024 * math.sin(a), z - r.uniform(.05, .02))], .0035, ("kiefer", "lack_rot", "lack_blau", "lack_gelb")[k], 6)
        return b
    o.fix(piece(f"lochwand_{w}_{hh}_{z}", f, 0), solid=False)


def teile_modellregal(o, w=1.5, hh=2.1):
    q = o.neu(-w / 2)
    q.fix(piece(f"wandregal_{w}_{hh}_modell", lambda: la.wall_shelf(w, hh, .36, "kiefer", 5, .08, False), .002))
    zz = la.levels(hh, 5, .08)
    felder = max(1, round(w / 1.05))
    q.p("cardboard_box_01", .32, -.19, zz[0] + .001, 90, mass=1.5, scale=.66)
    q.p("cardboard_box_01", .98, -.19, zz[0] + .001, 88, mass=1.5, scale=.66)
    for j, liste in ((1, (0, 3, 1)), (2, (2, 1, 0)), (3, (3, 0, 2))):
        for i, k in enumerate(liste):
            x = .22 + i * .50
            lose(q, piece(f"baukoerper_{k}", lambda: baukoerper(k), .001), x, -.19, zz[j] + .001, i * .4 - .3, .4)
    q.p("metal_toolbox", .35, -.18, zz[4] + .001, 0, solid=False, scale=.85)
    q.p("wicker_basket_01", 1.05, -.18, zz[4] + .001, 0, solid=False)


def platten(o):
    """An der Wand lehnende Platten: Holz, Kork, Schaum."""
    def f():
        b = MeshBuilder()
        for i, (w, hh, m) in enumerate((("eiche", 0, 0), ("kork", 0, 0)) if False else ((.95, 1.35, "kiefer"), (.85, 1.20, "stoff_weiss"), (.80, 1.05, "kork"), (.62, .90, "eiche_dunkel"))):
            an(b, lambda q: q.box(-w / 2, -.010, 0, w / 2, 0, hh, m), (i % 2) * .05, -.18 - i * .013, 0, rx=-(7.2 - i * .5))
        return b
    o.fix(piece("lehnplatten", f, .002))


def planauf(o, x, y, z):
    """Aufgerollter Plan auf dem Tisch, Enden rollen sich hoch."""
    def f():
        b = MeshBuilder()
        zeichnung(b, "grundriss", .84, .60, 12)
        for s in (-1, 1):
            mo.cloth(b, lambda u, v: (s * (.42 + .020 * math.sin(v * 4.2)), (u - .5) * .60, .0008 + .020 * (1 - math.cos(v * 4.2))), 2, 10, "papier")
        return b
    o.fix(piece("planauf", f, 0), x, y, z, solid=False)


def whiteboard(o, w=1.8, hh=1.05, z=1.55):
    """Weißwandtafel mit Skizzen."""
    def f():
        b, r = MeshBuilder(), random.Random(8)
        b.add(sc.frame_board(w, hh, "edelstahl", True, "lack_weiss"), T3(z=z - hh / 2))
        def skizze(q):
            L = lambda *p, m="lack_blau", s=.006: [linie(q, *a, *c, s, m) for a, c in zip(p, p[1:])]
            L((-.75, -.25), (-.75, .05), (-.55, .22), (-.35, .05), (-.35, -.25), (-.75, -.25))
            L((-.35, .05), (-.05, .14), (-.05, -.16), (-.35, -.25))
            L((-.55, .22), (-.25, .30), (-.05, .14))
            L((-.62, -.25), (-.62, -.06), (-.50, -.06), (-.50, -.25), m="lack_rot")
            for i in range(3):
                L((-.28 + i * .075, -.06 + i * .022), (-.28 + i * .075, .02 + i * .022), (-.235 + i * .075, .033 + i * .022), (-.235 + i * .075, -.047 + i * .022), (-.28 + i * .075, -.06 + i * .022), m="lack_rot")
            kreis(q, -.12, .37, .05, .006, "lack_orange", 14)
            for a in range(0, 360, 45):
                linie(q, -.12 + .065 * math.cos(GRAD(a)), .37 + .065 * math.sin(GRAD(a)), -.12 + .09 * math.cos(GRAD(a)), .37 + .09 * math.sin(GRAD(a)), .006, "lack_orange")
            L((-.90 + .06, -.27), (.02, -.27), m="lack_gruen")
            for i in range(6):
                y = .34 - i * .11
                kreis(q, .16, y + .012, .014, .004, "lack_schwarz", 10)
                schrift(q, .20, y, r.uniform(.30, .60), .028, r, ("lack_schwarz", "lack_blau")[i % 3 == 1])
            L((.12, -.30), (.80, -.30), m="lack_rot", s=.008)
        an(b, skizze, 0, -.0205, z, 90)
        return b
    o.fix(piece(f"whiteboard_{w}_{hh}", f, 0), solid=False)



def schreiner3(E):
    """3. OG: Loft eines Musikers. Flügel und Schlagzeug am Stahlfenster, Küche offen im Hintergrund, Regieraum in der Kammer."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas", "lack_schwarz"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", mat="lack_petrol"), E.tuer(4.60, "+", "-", mat="lack_petrol"))
    E.wand("u", B - .02, 7.44, Y1)
    R = E.raum("loft", 0, T, U, 7.30, "wand_blau", "dielen", stuck=0, vorhang=None, waende=dict(B="ziegel_weiss", S="ziegel_weiss", N="wand_weiss"))
    R.lampe("hanging_industrial_lamp", 3.9, 1.9, 1.2, 6.0, 1.45)
    R.lampe("hanging_industrial_lamp", 1.45, 5.45, 1.1, 5.0, 1.45)
    R.lampe("modern_ceiling_lamp_01", 3.0, 3.6, .9, 5.0)
    R.lampe("modern_ceiling_lamp_01", 4.7, 6.3, .8, 4.0)
    stahltraeger(R.frei(U / 2, 3.0, "S", E.hoehe - .008), U - .02)
    # Instrumente
    R.teppich(.18, .62, 2.15, 2.62, "teppich")
    schlagzeug(R.frei(1.12, 1.86, "N", .012))
    fluegel(R.frei(3.05, 1.38, "B"))
    klavierbank(R.frei(2.86, 1.38, "B"), 0, -.02)
    o = R.an("S", 3.0)
    o.p("industrial_wall_lamp", 0, 0, 2.05, mode="wall", an="licht", lz=.0, ly=-.25, energie=.5, reichweite=3.5, hell=True) if False else None
    # Sitzgruppe
    R.teppich(1.75, 3.05, 4.55, 5.15, "teppich_rot")
    R.frei(3.15, 4.62, "S", .012).p("sofa_02", 0, 0)
    R.frei(3.15, 4.62, "S", .012).p("throw_pillows_01", .52, .02, .40, -14, first=True, solid=False, scale=.85)
    o = R.frei(3.10, 3.55, "S", .012)
    o.p("industrial_coffee_table", 0, 0, 0, 0, scale=.75)
    o.p("Ukulele_01", 0, .0, 0, 0, mass=.4) if False else None
    buchstapel(o, 3, -.14, .10, .485, 21)
    o.p("tea_set_01", .16, -.08, .485, 0, only=["cup_small_01"], mass=.2)
    papiere(o, .10, .14, .484, 3, 9, .10, .08)
    R.frei(1.18, 3.62, -118 + 180, 0).p("mid_century_lounge_chair", 0, 0, 0, 0, scale=.88)
    # Plattenregal
    o = R.an("F", 3.05)
    plattenmoebel(o, 1.40)
    plattenspieler(o, -.38, -.012, .78)
    verst(o, .15, -.02, .78)
    o.p("ceramic_vase_01", .57, -.20, .782, 0, mass=.9, scale=.8)
    R.bild("F", 2.75, 1.75, "gemaelde_4", .80, .60)
    R.bild("F", 3.50, 1.75, "gemaelde_6", .46, .60)
    # Küche
    o = R.an("N", 2.52)
    zeile(o, [(.60, "spuele"), (.60, "herd"), (.60, "lade")], "lack_petrol", "eiche", "fliesen", [(0, .60, "l"), (1.20, .60, "r")])
    haube(o, .90)
    espresso(o, 1.50, -.10, .898)
    o.p("brass_pan_01", 1.04, -.17, .906, 160, mass=1.0, scale=.9)
    o.p("wooden_cutting_board", .06, -.30, .898, 98, solid=False, scale=.8) if False else None
    x, y, z = o.at(2.13, -.02)
    mo.set_fridge(E.H, x, y, z, o.rot, "emaille_rot")
    o = R.frei(1.38, 5.32, "S")
    o.p("round_wooden_table_01", 0, 0, 0, 0, scale=.745)
    for a, m in ((35, "k_senf"), (155, "lack_schwarz"), (275, "k_senf")):
        q = o.neu(0, 0, 0, GRAD(a))
        schalenstuhl(q, m, 0, -.70, math.pi)
    o.p("wooden_bowl_01", 0, .05, .754, 0, mass=.5)
    o.p("food_pears_asian_01", 0, .05, .775, 0, solid=False, scale=.9)
    garderobe(R.an("F", 5.50), .75, 3, 1)
    schuhe(R.an("F", 5.50), "leder", 0, -.18)
    R.bild("N", 3.92, 1.70, "gemaelde_1", .50, .66)
    R.bild("B", 3.55, 1.80, "gemaelde_5", 1.10, .82)
    R.an("B", 4.35).p("potted_plant_01", 0, -.40, 0, 60, scale=1.1)
    # Regieraum
    R = E.raum("regie", K0, T, K1, 5.86, "wand_musik", "dielen", stuck=0, vorhang=None, waende=dict(S="ziegel_weiss"))
    R.lampe("modern_ceiling_lamp_01", K0 + 1.33, 2.4, .9, 5.0)
    R.lampe("modern_ceiling_lamp_01", K0 + 1.5, 4.6, .9, 4.5)
    R.teppich(K0 + .35, 1.75, K1 - .25, 3.9, "teppich")
    o = R.frei(K0 + 1.33, 1.42, "N")
    mischpult(o)
    for s in (-1, 1):
        monitorbox(R.frei(K0 + 1.33 + s * 1.02, .80, 180), 0, 0, 0, GRAD(18) * s, .42, 1.02)
    buerostuhl(R.frei(K0 + 1.33, 2.38, "S", .012), "leder", 0, 0, .3)
    schaumstoff(R.an("B", 1.35), 0, 1.70, 2, 3)
    schaumstoff(R.an("F", 1.35), 0, 1.70, 2, 3)
    o = R.an("B", 3.08)
    for i, (a, m, r) in enumerate((("akustik", "kiefer", "eiche_dunkel"), ("strom", "lack_rot", "eiche"), ("strom", "k_nebel", "eiche"))):
        gitarre_wand(o, a, m, r, -.46 + i * .46, 1.12)
    verstaerker(o, -.32, -.03, 0, 0)
    verstaerker(o, .42, -.03, 0, 0, .46, .40, "leder")
    keyboard(R.an("F", 3.35), 0, -.26)
    o = R.an("F", 4.75)
    geraeteschrank(o)
    for i in range(3):
        goldplatte(R.an("F", 3.35), (i - 1) * .56, 1.72, ("messing", "edelstahl", "messing")[i])
    R.bild("B", 3.3, 1.75, "foto_2", .62, .44) if False else None
    mikrofon(R.an("N", K0 + 1.55), 0, -.36, .5)
    R.an("N", K0 + 1.75).p("wooden_stool_01", -.30, -.45, 0, 10, mass=3.0, scale=1.1)
    schaumstoff(R.an("N", K0 + 1.72), 0, 1.70, 3, 3)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "wand_schlaf", "dielen", stuck=.06, stoff="leinen_nacht", waende=dict(B="ziegel_weiss"))
    R.lampe()
    bett(R.an("B", 10.17), 1.5, "eiche_dunkel", "stoff_ziegel", tisch="painted_wooden_nightstand", th=.62)
    schrank(R.an("S", 1.40), "lack_petrol")
    R.teppich(1.1, 8.75, 2.85, 11.0, "teppich_blau")
    o = R.an("F", 9.9)
    o.p("vintage_wooden_drawer_01", 0, -.40, 0, 0, scale=.76)
    o.p("boombox", -.28, -.32, .835, 8, an="klang:radio", dauer=True, scale=.8)
    o.p("standing_picture_frame_02", .42, -.30, .835, 20, solid=False)
    R.bild("F", 9.9, 1.72, "foto_1", .75, .52)
    R.bild("B", 10.17, 1.85, "gemaelde_3", 1.0, .70)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad", "boden_terrazzo", kachel=("fliesen_bad", 2.05), stuck=.05, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    dusche(R.an("S", U - .022, .014), "r")
    waschbecken(R.an("F", 9.65))
    wc(R.an("N", 5.05))
    waschmaschine(R.an("B", 9.95))
    R.an("B", 9.95).p("wicker_basket_02", 0, -.30, .852, 0, mass=.8, solid=False)
    handtuch(R.an("B", 8.95), "stoff_ziegel")
    badematte(R.frei(5.45, 8.75, "S"))


def goldplatte(o, x, z, m="messing"):
    """Gerahmte Schallplatte."""
    def f():
        b = MeshBuilder()
        b.box(-.21, -.012, -.27, .21, 0, .27, "k_nacht")
        b.sweep(rect(-.23, -.29, .23, .29), [(0, 0), (0, .030), (-.024, .030), (-.024, 0)], front(), "lack_schwarz", closed=True)
        an(b, lambda q: q.lathe([(.150, 0), (.150, .003), (.052, .0035)], 0, 0, m, 40), 0, -.012, .06, 90)
        for r in (.075, .10, .125):
            reif(b, [(r, 0), (r + .001, 0), (r + .001, .0045), (r, .0045)], m, 0, -.012, .06, 90, n=40)
        scheibe(b, .050, .0045, "lack_wein", 0, -.012, .06, 90, n=28)
        b.box(-.09, -.014, -.215, .09, -.012, -.145, "schriftgold")
        for i in range(3):
            b.box(-.07 + i * .01, -.0146, -.165 - i * .018, .07 - i * .015, -.014, -.160 - i * .018, "lack_schwarz")
        return b
    o.fix(piece("goldplatte_" + m, f, 0), x, 0, z, solid=False)


def verst(o, x, y, z):
    """Stereoverstärker mit Zeigern."""
    def f():
        b = MeshBuilder()
        b.box(-.21, -.33, .014, .21, 0, .135, "eiche_dunkel")
        b.box(-.20, -.338, .022, .20, -.33, .127, "edelstahl")
        for s in (0, 1):
            b.box(-.18 + s * .10, -.340, .055, -.09 + s * .10, -.338, .110, "leuchtschrift")
            an(b, lambda q: q.box(-.0008, -.001, 0, .0008, 0, .04, "lack_schwarz"), -.135 + s * .10, -.3402, .060, ry=-25 + s * 35)
        for a, r in ((.07, .016), (.145, .026)):
            scheibe(b, r, .020, "edelstahl", a, -.338, .078, 90)
        for i in range(5):
            b.box(-.18 + i * .04, -.344, .032, -.155 + i * .04, -.338, .042, "lack_schwarz")
        for sx in (-1, 1):
            for yy in (-.30, -.03):
                b.lathe([(.018, 0), (.018, .015)], sx * .18, yy, "gummi", 12)
        return b
    o.fix(piece("stereoverstaerker", f, .0015), x, y, z, solid=False)


def geraeteschrank(o, hh=1.25):
    """Rollschrank mit Studiogeräten."""
    def f():
        b, r, w, d = MeshBuilder(), random.Random(7), .54, .50
        for s in (-1, 1):
            b.box(s * w / 2 - .012, -d, .08, s * w / 2 + .012, 0, hh, "lack_schwarz")
            for yy in (-d + .06, -.06):
                scheibe(b, .035, .03, "gummi", s * (w / 2 - .02) - .015, yy, .038, 0, 90, n=16)
        for z in (.08, hh - .02):
            b.box(-w / 2, -d, z, w / 2, 0, z + .02, "lack_schwarz")
        z = .115
        while z < hh - .08:
            e_ = r.choice((.044, .088, .088, .132))
            if z + e_ > hh - .025:
                e_ = .044
            m = r.choice(("lack_anthrazit", "edelstahl", "k_nacht", "lack_schwarz"))
            b.box(-w / 2 + .014, -d + .01, z, w / 2 - .014, -.05, z + e_ - .003, m)
            k = r.randint(4, 9)
            for i in range(k):
                x = -.20 + i * .40 / k
                if r.random() < .3 and e_ > .05:
                    b.box(x, -d + .006, z + .02, x + .03, -d + .01, z + e_ - .025, r.choice(("leuchtgruen", "leuchtschrift")))
                else:
                    scheibe(b, .012 if e_ > .05 else .008, .014, r.choice(("lack_schwarz", "lack_weiss", "edelstahl")), x + .012, -d + .010, z + e_ / 2, 90, n=12)
            scheibe(b, .004, .003, "leuchtrot", .225, -d + .01, z + e_ / 2, 90, n=8)
            z += e_
        return b
    o.fix(piece(f"geraeteschrank_{hh}", f, .001), 0, -.02)


def haube(o, x, z=1.52, w=.60, oben=None, m="edelstahl"):
    """Dunstabzugshaube mit Schacht bis zur Decke."""
    hh = oben or 3.12

    def f():
        b = MeshBuilder()
        loft(b, [[(p[0], p[1], q) for p in rect(-a, -d, a, 0)] for a, d, q in ((w / 2, .48, 0), (w / 2, .48, .055), (.13, .27, .20))], m)
        b.s = [False] * len(b.s)
        b.box(-.13, -.27, .20, .13, 0, hh - z, m)
        b.box(-w / 2 + .05, -.43, -.003, w / 2 - .05, -.05, 0, "lack_grau")
        for i in range(3):
            scheibe(b, .008, .006, "lack_schwarz", -.04 + i * .04, -.48, .028, 90, n=10)
        return b
    o.fix(piece(f"haube_{w}_{hh}_{z}_{m}", f, .002), x, 0, z, solid=False)


def badematte(o, m="wolle_taube"):
    o.fix(piece("badematte_" + m, lambda: ki.badematte(m), 0), solid=False)


def brasserie2(E):
    """2. OG: Wohnung des Küchenchefs. Schauküche mit Insel und langer Tafel, Salon mit Kamin, Kochbuchbibliothek, Ankleide."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas", "lack_laden"))
    E.wand("u", 4.92, T, 7.30, E.tuer(3.85, art="durchgang", w=1.5, hh=2.4), E.tuer(6.25, "+", "-", "glas"))
    E.wand("y", 5.20, 5.06, U, E.tuer(7.0, "-", "+", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(5.72, "+", "+"), E.tuer(7.5, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    E.wand("u", 3.95, 7.44, Y1, E.tuer(8.10, "-", "-"))
    R = E.raum("kueche", 0, T, 4.92, 7.30, "wand_kueche", "boden_terra", stuck=.14, vorhang="schal", stoff="leinen_natur")
    R.lampe("Chandelier_03", 2.05, 1.95, 1.4, 6.0, .80)
    R.lampe("", 2.30, 5.35, 1.1, 5.0, .75)
    R.lampe("modern_ceiling_lamp_01", 3.95, 4.6, .8, 4.5)
    # Tafel
    o = R.frei(2.05, 1.95, "S")
    tisch(o, 2.60, 1.00, .76, "eiche_dunkel", "eiche_dunkel")
    for x in (-.86, 0, .86):
        for q in (-1, 1):
            o.p("dining_chair_02", x, q * .72, 0, 0 if q > 0 else 180, mass=6.0)
            gedeck(o, x, q * .33, .761, 0 if q < 0 else math.pi)
    o.p("brass_candleholders", -.43, 0, .761, 0, only=["_02"], mass=.8)
    o.p("wine_bottles_01", .40, .02, .761, 0, only=["bordeaux"], mass=1.2)
    o.p("wooden_bowl_01", 0, 0, .761, 30, mass=.5, scale=.9)
    o.p("food_pomegranate_01", 0, 0, .785, 0, solid=False)
    # Schauküche
    o = R.an("B", 3.58)
    einbaukuehl(o, "lack_laden", 2.30)
    zeile(o.neu(.62), [(.60, "lade")], "lack_laden", "marmor", "fliesen_gruen", [(.06, .54, "l")], glatt=False, hang=.85)
    q = o.neu(1.84)
    profiherd(q)
    q.fix(piece("herdfliesen", lambda: E._quader(-.60, -.012, .90, .60, 0, 2.3, "fliesen_gruen"), 0), solid=False)
    haube(q, 0, 1.62, 1.24, 2.98, "messing")
    messerleiste(q, 0, 1.38)
    q.p("brass_pot_01", -.40, -.20, .946, 0, mass=1.2, scale=.8)
    q.p("brass_pan_01", .02, -.40, .946, 0, mass=1.0, scale=.95)
    q.p("pot_enamel_01", .40, -.20, .946, 0, mass=1.0)
    zeile(o.neu(2.46), [(.60, "spuele"), (.60, "lade")], "lack_laden", "marmor", "fliesen_gruen", [(0, .60, "l"), (.60, .60, "r")], glatt=False, hang=.85)
    o.p("wooden_cutting_board", 3.34, -.25, .899, 85, mass=.6)
    o.p("yellow_onion", 3.34, -.22, .938, 0, solid=False)
    o.p("ceramic_vase_04", .90, -.20, .899, 30, mass=.8, scale=.75)
    q = R.frei(2.45, 6.55, "B")                               # Insel
    zeile(q, [(.60, "lade"), (.60, "spuele"), (.60, "lr"), (.60, "lade")], "eiche_dunkel", "marmor", None, glatt=False, insel=True)
    q.p("wooden_cutting_board", 1.62, -.22, .899, 5, mass=.6)
    q.p("sweet_potato", 1.55, -.20, .937, 80, solid=False)
    q.p("lemon", 1.72, -.24, .935, 60, solid=False)
    q.p("wicker_basket_01", 2.10, .04, .899, 90, mass=.4, scale=.9)
    for x, y, n in ((2.06, .0, "food_avocado_01"), (2.13, .08, "food_lime_01"), (2.12, -.05, "food_apple_01")):
        q.p(n, x, y, .925, x * 100, solid=False)
    q.p("tea_set_01", .20, .08, .899, 0, only=["plate_large_circular_03"], solid=False)
    q.p("croissant", .20, .08, .915, 30, mass=.1)
    for x in (.45, 1.2, 1.95):
        q.p("bar_chair_round_01", x, .52, 0, 180 + x * 20, mass=5.0, scale=.92)
    topfhimmel(R.frei(2.30, 5.35, 90, E.hoehe - .008), 1.9, .62, .82)
    o = R.an("N", 3.10)
    o.p("vintage_cabinet_01", 0, -.36, 0)
    R.an("F", 2.62).p("potted_plant_02", 0, -.40, 0, 20, scale=.9)
    R.bild("B", 1.95, 1.70, "gemaelde_4", 1.20, .86)
    R.an("N", 1.55).p("wall_clock", 0, 0, 1.95, mode="wall")
    weinregal(R.an("F", 1.60), 1.2, 2.1, 2)
    # Salon
    R = E.raum("salon", 5.06, T, U, 5.20, "tapete_damast_gold", "parkett", stuck=.16, paneel=.95, stoff="vorhang_d", gardine=True)
    R.lampe("Chandelier_01", 6.8, 2.6, 1.4, 6.0, .75)
    kamin(R.an("F", 2.05))
    R.an("F", 2.05).p("ornate_mirror_01", 0, 0, 1.75, mode="wall", scale=1.35)
    R.an("F", 2.05).p("mantel_clock_01", -.45, -.17, 1.122, 0, an="klang:gong")
    R.an("F", 2.05).p("brass_vase_01", .52, -.17, 1.122, 0, mass=1.5, scale=.62)
    sofa(R.an("B", 1.82), 2.15, "stoff_ziegel", kissen=("stoff_senf", "leinen_natur"))
    R.teppich(5.85, .95, 7.95, 3.25, "teppich")
    R.frei(6.85, 2.0, "F", .012).p("modern_coffee_table_01", 0, 0, 0, 90 if False else 0, scale=.95)
    buchstapel(R.frei(6.85, 2.0, "F", .012), 3, .02, -.28, .375, 31)
    R.frei(6.85, 2.0, "F", .012).p("tea_set_01", .05, .25, .375, 0, only=["cup_small_01"], mass=.2)
    R.frei(7.15, 3.55, 8, .0).p("GreenChair_01", 0, 0, 0, 0)
    R.an("F", .80).p("potted_plant_01", 0, -.36, 0, 80, scale=.95) if False else None
    R.an("N", 5.75).p("GothicCommode_01", 0, -.32, 0, 0, scale=.85)
    R.an("N", 5.75).p("ceramic_vase_01", -.25, -.30, 1.032, 0, mass=1.0)
    R.bild("N", 5.75, 1.95, "gemaelde_3", .72, .52)
    R.bild("B", 1.82, 1.85, "gemaelde_6", 1.15, .85)
    # Kochbuchbibliothek
    R = E.raum("bibliothek", K0, T, K1, 5.86, "tapete_deco_petrol", "parkett", stuck=.14, stoff="vorhang_d", gardine=False)
    R.lampe(u=K0 + 1.3, y=1.7)
    R.lampe(u=K0 + 1.3, y=4.3)
    R.teppich(K0 + .25, 2.7, K0 + 1.95, 5.2, "teppich_rot")
    R.frei(K0 + .45, 5.25, "S").p("side_table_tall_01", 0, 0, 0, 0, mass=4.0, scale=.72)
    buecherwand(R.an("F", 3.55), 3.2, 2.50, "eiche_dunkel", 7, 41, kranz=True)
    o = R.an("B", 1.75)
    o.p("metal_office_desk", 0, -.50, 0, 0, scale=.86) if False else tisch(o.neu(0, -.40), 1.50, .72, .75, "eiche_dunkel", "eiche_dunkel")
    schreibmaschine(o, -.18, -.28, .751, "lack_wein")
    papiere(o, .42, -.40, .751, 5, 8, .16, .12)
    o.p("industrial_pipe_lamp", .60, -.18, .751, -20, an="licht", lz=.30, ly=.06, energie=.7, reichweite=3.0, hell=True, solid=False)
    o.p("gallinera_chair", -.05, -.98, 0, 184, mass=8.0, scale=.95)
    pinnwand(o, 1.15, .70, 1.62, 11)
    R.an("N", K0 + 1.75).p("mid_century_lounge_chair", 0, -.72, 0, 20, scale=.88)
    R.bild("N", K0 + 1.75, 1.75, "gemaelde_2", .85, .62)
    # Diele
    R = E.raum("diele", 5.06, 5.34, U, 7.30, "tapete_deco_schwarz", "parkett", stuck=.12, paneel=.95, paneelfarbe="lack_laden")
    R.lampe("lantern_chandelier_01", 6.8, 6.3, 1.0, 5.0, .55)
    garderobe(R.an("S", 8.05), .80, 3, 3)
    schuhe(R.an("S", 8.05), "leder", 0, -.18)
    o = R.an("N", 6.62)
    o.p("side_table_tall_01", 0, -.22, 0, 0, mass=4.0)
    o.p("brass_vase_02", 0, -.22, .762, 0, mass=1.0, scale=.7)
    R.bild("S", 6.10, 1.70, "foto_3", .60, .42)
    # Ankleide
    R = E.raum("ankleide", 4.09, 7.44, B - .02, Y1, "tapete_streifen_salbei", "parkett", stuck=.12)
    R.lampe(energie=1.1, reichweite=4.5)
    schrank(R.an("N", 5.08), "eiche_dunkel")
    schrank(R.an("F", 9.42), "eiche_dunkel")
    R.frei(5.0, 9.45, "F").p("Ottoman_01", 0, 0, 0, 0, scale=.78)
    R.an("B", 9.45).p("ornate_mirror_01", 0, 0, 1.35, mode="wall", scale=1.9)
    kochjacke(R.an("B", 10.45))
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, 3.95, Y1, "tapete_ranken", "parkett", stuck=.14, stoff="stoff_salbei", gardine=True)
    R.lampe("chinese_chandelier", 1.9, 9.5, 1.1, 5.0, .55)
    bett(R.an("B", 9.75), 1.8, "eiche_dunkel", "stoff_salbei", 1.2, 5)
    R.teppich(1.3, 8.5, 3.1, 11.0, "teppich_blau")
    R.bild("B", 9.75, 1.85, "gemaelde_5", 1.05, .75)
    o = R.an("S", 1.30)
    o.p("ClassicConsole_01", 0, -.32, 0, 0, scale=.9)
    o.p("ornate_mirror_01", 0, 0, 1.55, mode="wall", scale=1.1)
    o.p("antique_ceramic_vase_01", -.45, -.28, .858, 0, mass=1.5, scale=.8)
    o.p("alarm_clock_01", .40, -.26, .858, -10, mass=.3, an="klang:ticken") if False else o.p("vintage_pocket_watch", .40, -.26, .858, 0, solid=False, mode="floor") if False else None
    R.frei(3.10, 10.55, -160 + 180, 0).p("Rockingchair_01", 0, 0, 0, 0) if False else None
    R.an("F", 9.9).p("chinese_stool", 0, -.32, 0, 0, mass=4.0, scale=.8)
    buchstapel(R.an("F", 9.9), 4, 0, -.31, .505, 44)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad", "boden_schach", kachel=("fliesen_gruen", 1.45), stuck=.08, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.75))
    wc(R.an("F", 8.80))
    handtuch(R.an("B", 9.35), "stoff_senf")
    badematte(R.frei(7.45, 10.35, "S"), "wolle_senf")
    R.an("B", 10.15).p("wicker_basket_02", 0, -.22, 0, 90, mass=.8)


def kochjacke(o):
    """Weiße Kochjacke am Haken mit Mütze auf Bord."""
    def f():
        b = MeshBuilder()
        b.box(-.30, -.022, 1.62, .30, 0, 1.72, "eiche_dunkel")
        b.tube([(0, -.02, 1.67), (0, -.075, 1.67), (0, -.085, 1.695)], .006, "messing", 8)
        from stockmoebel import _jacke
        _jacke(b, 0, 1.665, "stoff_weiss", 2, .85)
        for s in (-1, 1):
            for k in range(5):
                ki.ball(b, s * .045, -.205 + .010 * k, 1.42 - k * .085, .009, .006, .009, "lack_schwarz", 8)
        b.box(-.28, -.24, 1.80, .28, 0, 1.822, "eiche_dunkel")
        b.lathe([(.095, 1.822), (.098, 1.825), (.098, 1.90), (.10, 1.905)], -.05, -.12, "stoff_weiss", 28)
        g = [[(-.05 + q * (1 + .09 * math.sin(k * 7 * TAU / 42)) * math.cos(TAU * k / 42), -.12 + q * (1 + .09 * math.sin(k * 7 * TAU / 42)) * math.sin(TAU * k / 42), z) for k in range(42)] for q, z in ((.092, 1.90), (.115, 1.95), (.128, 2.01), (.120, 2.06), (.08, 2.085), (.02, 2.09))]
        loft(b, g, "stoff_weiss")
        return b
    o.fix(piece("kochjacke", f, 0), solid=False)


def brasserie3(E):
    """3. OG: Billardclub 147. Zwei Tische unter grünen Schirmen, Bar, Dartzimmer, Klubzimmer mit Kamin und Kartentisch."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(2.0, "+", "-", "glas", "eiche_dunkel"))
    E.wand("y", 7.30, 0, U, E.tuer(4.95, "+", "-", "glas", "eiche_dunkel"), E.tuer(7.5, "+", "-", "tuer", "eiche_dunkel"))
    E.wand("u", B - .02, 7.44, Y1)
    R = E.raum("saal", 0, T, U, 7.30, "wand_gruen", "dielen", stuck=.08, paneel=.98, paneelfarbe="eiche_dunkel", vorhang="schal", stoff="vorhang")
    for i, u in enumerate((1.95, 4.95)):
        o = R.frei(u, 2.72, 90)
        billardtisch(o)
        billardleuchte(R.frei(u, 2.72, 90, E.hoehe - .008), 1.5, .78)
        for y in (2.10, 3.34):
            R.lampe("", u, y, .85, 3.6, .80)
        aufbau(o, .8005, i == 1, 4)
        if i:
            lose(o, piece("queue_liegend", queue_, 0), -.10, .075, .8005, math.atan(.25), .5)
    R.lampe(u=1.95, y=6.55, energie=.9, reichweite=4.0)
    R.lampe(u=6.9, y=5.9, energie=.9, reichweite=4.5)
    R.lampe(u=7.4, y=2.6, energie=.7, reichweite=4.0)
    # Bar
    L = 3.40
    o = R.an("N", .28)
    o.fix(piece("rueckbar_147", lambda: la.wall_shelf(L, 2.28, .34, "eiche_dunkel", 5, .92, True, "spiegel"), .002))
    def unterbau():
        b = MeshBuilder()
        b.box(.0, -.48, .0, L, -.35, .08, "lack_schwarz")
        b.box(-.01, -.52, .90, L + .01, -.33, .945, "marmor_dunkel")
        return b
    o.fix(piece("rueckbar_platte", unterbau, .002))
    for i in range(4):
        w = L / 4
        o.fix(piece("rueckbar_unter", lambda: carcass(w, .82, .13, "eiche_dunkel", shelves=()), .001), i * w, -.345, .08)
        o.move(piece(f"rueckbar_tuer_{i % 2}", lambda: front_panel(w, .80, "eiche_dunkel", "lr"[i % 2]), .0015), i * w + (w if i % 2 else 0), -.478, .09, ("dreh", 95 if i % 2 else -95))
    Fl = lambda n: ("wine_bottles_01", dict(only=[n]), .12)
    la.shelf_props(o, L, 2.28, 5, .34, [Fl("bordeaux"), Fl("champagne"), Fl("alsace"), Fl("burgundy"), ("brass_goblets", dict(scale=.8), .42), ("brass_vase_04", {}, .13)], random.Random(12), .92, skip=.08)
    q = R.an("N", .28, 1.32)
    q.fix(piece("theke_147", lambda: la.desk(L, .60, 1.08, "eiche_dunkel", "marmor_dunkel"), .003))
    zapfanlage(q, 1.15, -.30, 1.121)
    def glaeser():
        b = MeshBuilder()
        for i in range(8):
            bierglas(b, (i % 4) * .085, -(i // 4) * .085, 0, False)
        return b
    q.fix(piece("glaeserreihe", glaeser, 0), 1.55, -.14, 1.121, solid=False)
    for x in (.55, 2.42):
        def bier():
            b = MeshBuilder()
            bierglas(b, 0, 0, 0)
            return b
        lose(q, piece("bier", bier, 0), x, -.45, 1.121, 0, .4)
    q.p("CashRegister_01", 2.95, -.27, 1.121, 180, scale=.72)
    q.p("wooden_bowl_02", .72, -.38, 1.121, 0, mass=.2)
    for i in range(4):
        q.p("bar_chair_round_01", .42 + i * .84, -1.02, 0, 180 + i * 17, mass=5.0)
    raumtext(R.an("N", 4.05) if False else R.an("N", 1.98), "CLUB 147", .10, 0, -.36, 2.33, "schriftgold", "Limelight", .004) if False else None
    # Wände
    queuestaender(R.an("F", 3.35), 7, .90)
    musikbox(R.an("F", .98))
    for y in (4.45,):
        klubsessel(R.an("F", y), 0, -.52)
    R.an("F", 5.28).p("side_table_tall_01", 0, -.24, 0, 0, mass=4.0, scale=.78)
    R.an("F", 5.28).p("brass_goblets", 0, -.24, .595, 0, only=["_01"], mass=.3, scale=.8)
    R.bild("F", 4.45, 1.62, "foto_3", .66, .46)
    o = R.frei(6.55, 5.25, "S")
    stehtisch(o)
    lose(o, piece("bier", lambda: None, 0), .10, .08, 1.092, 0, .4)
    for a in (40, 215):
        o.neu(0, 0, 0, GRAD(a)).p("metal_stool_01", 0, .60, 0, 0, mass=5.0, scale=.92)
    punktetafel(R.an("B", 2.72), 1.62)
    for y, n in ((1.35, "gemaelde_2"), (4.25, "gemaelde_4")):
        R.bild("B", y, 1.62, n, .70, .52)
    R.an("B", 5.0).p("vintage_telephone_wall_clock", 0, 0, 1.55, mode="wall")
    R.an("N", 6.28).p("painted_wooden_bench", 0, -.28, 0, 0, scale=.95)
    R.bild("N", 6.28, 1.62, "foto_1", .72, .50)
    # Dartzimmer
    R = E.raum("dart", K0, T, K1, 5.86, "wand_rot", "dielen", stuck=.08, paneel=.98, paneelfarbe="eiche_dunkel", vorhang="schal", stoff="vorhang")
    R.lampe(u=K0 + 1.33, y=1.9, energie=.8, reichweite=4.0)
    R.lampe(u=K0 + 1.33, y=4.4, energie=1.0, reichweite=4.0)
    o = R.an("N", K0 + 1.33)
    dartplatz(o, 1.73 if False else 1.66)
    o.fix(piece("abwurflinie", lambda: E._quader(-.45, -.02, 0, .45, .02, .010, "messing"), .003), 0, -2.37, 0, solid=False)
    o = R.an("F", 1.55)
    stehtisch(o.neu(0, -.42))
    for x in (-.62, .62):
        o.p("metal_stool_01", x, -.44, 0, x * 50, mass=5.0, scale=.92)
    o.p("brass_vase_03", .05, -.42, 1.092, 0, mass=.4)
    lose(o, piece("bier", lambda: None, 0), -.12, -.50, 1.092, 0, .4)
    fernseher(R.an("F", 3.30), 1.05, wandhoch=1.62)
    R.bild("B", 4.0, 1.62, "gemaelde_1", .62, .80)
    for y, n in ((4.55, "foto_0"), (5.15, "foto_2")):
        R.bild("F", y, 1.62, n, .42, .56)
    R.an("F", 4.85).p("wine_barrel_01", 0, -.42, 0, 0, scale=.85)
    R.an("F", 4.85).p("wine_bottles_01", .08, -.42, .742, 0, only=["burgundy"], mass=1.2)
    R.an("B", 4.85).p("painted_wooden_bench", 0, -.27, 0, 0, scale=.95)
    # Klubzimmer
    R = E.raum("klub", 0, 7.44, B - .02, Y1, "tapete_damast_gruen", "parkett", stuck=.08, paneel=.95, paneelfarbe="eiche_dunkel", stoff="vorhang_d")
    R.lampe(u=1.55, y=9.6, energie=1.0, reichweite=5.0)
    R.lampe(u=4.6, y=9.5, energie=1.0, reichweite=5.0)
    o = R.frei(1.50, 9.70, "S")
    kartentisch(o)
    for k in range(4):
        q = o.neu(0, 0, 0, k * HALF)
        q.p("dining_chair_02", 0, .86, 0, 0, mass=6.0)
    R.teppich(3.25, 8.35, 5.65, 10.85, "teppich")
    kamin(R.an("F", 9.60), "eiche_dunkel", 1.40, 1.10)
    R.an("F", 9.60).p("horse_statue_01", -.45, -.18, 1.102, 20, mass=1.0)
    R.an("F", 9.60).p("mantel_clock_01", .10, -.17, 1.102, 0, an="klang:gong")
    R.bild("F", 9.60, 1.72, "gemaelde_5", 1.05, .74)
    for y, a in ((8.72, 24), (10.48, -24)):
        klubsessel(R.frei(3.80, y, 90 + a, .012))
    o = R.frei(4.60, 9.60, "S", .012)
    o.p("chinese_tea_table", 0, 0, 0, 0, scale=.86)
    o.p("chess_set", 0, 0, .432, 5, mass=1.0, scale=.72)
    buecherwand(R.an("S", 1.85), 2.6, 2.20, "eiche_dunkel", 6, 51, kranz=False)
    R.bild("B", 9.70, 1.62, "gemaelde_3", .95, .70)
    R.bild("N", 5.10, 1.62, "gemaelde_6", .90, .66)
    o = R.an("N", 5.30)
    o.p("ClassicConsole_01", -.10, -.31, 0, 0, scale=.82)
    o.p("brass_vase_01", -.45, -.28, .782, 0, mass=1.5, scale=.7)
    o.p("wooden_candlestick", 0, -.42, .742, 0, mass=.4) if False else None
    R.an("N", 1.05).p("potted_plant_02", 0, -.40, 0, 0)
    # WC
    R = E.raum("wc", B + .12, 7.44, U, Y1, "wand_gruen", "boden_schach", kachel=("fliesen", 1.45), stuck=.05, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(u=7.5, y=9.3, energie=1.0, reichweite=4.5)
    wc(R.an("N", 7.50))
    waschbecken(R.an("F", 9.10))
    handtuch(R.an("F", 9.95), "stoff_weiss", .45)
    urinal(R.an("B", 9.75))
    R.an("B", 8.7).p("korean_fire_extinguisher_01", 0, -.20, 0, 0, scale=.9) if False else None


def apotheke2(E):
    """2. OG: Hausarztpraxis. Empfang in der Diele, Wartezimmer und Sprechzimmer zur Straße, Labor in der Kammer, Untersuchung am Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(3.95, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(2.55, "-", "+", "glas"), E.tuer(3.95, "-", "-"))
    E.wand("u", 3.20, T, 5.20)
    E.wand("y", 7.30, 0, U, E.tuer(4.0, "+", "+"), E.tuer(5.75, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Empfang
    R = E.raum("empfang", 0, 5.34, U, 7.30, "wand_weiss", "linoleum", stuck=.04, waende=dict(B="k_salbei"))
    for u in (1.1, 3.4, 5.7):
        R.lampe(u=u, y=6.32, energie=.9, reichweite=4.5)
    o = R.frei(1.16, 6.60, "F")
    empfang(o, 1.36, "eiche", "marmor", None)
    telefon(o, .34, -.18, .751, math.pi)
    o.p("ceramic_vase_02", .42, -.60, 1.102, 0, mass=.8, scale=.7)
    zeitschriften(o, -.30, -.60, 1.10, 3, 1)
    buerostuhl(R.frei(.72, 6.75, "S"), "k_salbei", 0, 0, 2.2)
    aktenschrank(R.an("B", 5.64))
    raumtext(R.an("B", 6.55), "Dr. Linden", .17, 0, -.004, 1.88, "messing", "Playfair", .010)
    raumtext(R.an("B", 6.55), "ALLGEMEINMEDIZIN", .055, 0, -.004, 1.70, "messing", "PoiretOne", .006)
    o = R.an("S", 5.60)
    garderobe(o, .90, 3, 5)
    wasserspender(R.an("N", 4.92))
    poster(R.an("S", 3.25) if False else R.an("N", 2.75), "auge", 0, 1.62)
    R.an("S", 6.62).p("potted_plant_01", 0, -.36, 0, 0, scale=.95) if False else None
    R.an("N", 2.05).p("potted_plant_02", 0, -.38, 0, 0, scale=.85)
    # Wartezimmer
    R = E.raum("warten", 0, T, 3.20, 5.20, "wand_familie", "linoleum", stuck=.05, vorhang="schal", stoff="leinen_taube")
    R.lampe(energie=1.2)
    o = R.an("B", 2.75)
    for i, m in enumerate(("k_salbei", "lack_weiss", "k_salbei", "k_senf")):
        schalenstuhl(o, m, -.96 + i * .64, -.36)
    o = R.an("F", 2.55)
    for i, m in enumerate(("lack_weiss", "k_salbei", "lack_weiss")):
        schalenstuhl(o, m, -.64 + i * .64, -.36)
    R.teppich(.95, 1.75, 2.30, 3.70, "teppich_blau")
    o = R.frei(1.62, 2.70, "F", .012)
    o.p("modern_coffee_table_01", 0, 0, 0, 0, scale=.92)
    zeitschriften(o, 0, .18, .363, 5, 1)
    zeitschriften(o, .02, -.25, .363, 4, 2)
    R.bild("B", 2.75, 1.62, "gemaelde_1", 1.15, .80)
    R.bild("F", 2.55, 1.62, "gemaelde_5", 1.0, .72)
    R.an("N", 1.0).p("wall_clock", 0, 0, 1.95, mode="wall")
    o = R.an("N", .88)
    o.p("painted_wooden_shelves", -.35, -.20, 0, 0, scale=.9) if False else None
    ki.set_buecher(o.H, o, -.55, 4, 3, 3) if False else None
    kinderecke(R, .62, 4.62)
    R.an("B", .78).p("potted_plant_01", 0, -.42, 0, 0, scale=.9) if False else None
    # Sprechzimmer
    R = E.raum("sprechzimmer", 3.34, T, U, 5.20, "wand_weiss", "parkett_eiche", stuck=.08, vorhang="schal", stoff="stoff_salbei", waende=dict(B="k_nebel"))
    R.lampe(u=4.7, y=2.2, energie=1.1, reichweite=5.0)
    R.lampe(u=5.9, y=3.9, energie=.9, reichweite=4.5)
    o = R.frei(4.86, 2.05, "F")
    tisch(o, 1.70, .80, .75, "eiche", "lack_anthrazit", True)
    rechner(o.neu(.42, 0, 0, math.pi), 0, 0, .751)
    stethoskop(o, -.42, .10, .751)
    papiere(o, -.10, .12, .751, 3, 5, .10, .08)
    o.p("clipboard", -.66, -.12, .751, 12, solid=False)
    wirbelsaeule(o, .72, -.24, .751, .50)
    buerostuhl(R.frei(4.06, 2.05, "F"), "leder", 0, 0, .15)
    for y, d in ((1.62, 12), (2.45, -10)):
        schalenstuhl(R.frei(5.62, y, "B"), "k_salbei", 0, 0, GRAD(d))
    liege(R.frei(U - .39, 1.75, "N"), "k_salbei")
    buecherregal(R.an("B", 3.05), 1.10, 2.10, "eiche", 7)
    sehtafel(R.an("N", 5.20))
    personenwaage(R.an("N", 4.86)) if False else personenwaage(R.an("N", 5.72))
    glasschrank(R.an("N", 6.52), .90, 1.85)
    poster(R.an("F", 2.20), "skelett", 0, 1.62)
    # Labor
    R = E.raum("labor", K0, T, K1, 5.86, "wand_weiss", "linoleum_blau", stuck=.04, vorhang="rollo", stoff="stoff_weiss")
    R.lampe(u=K0 + 1.3, y=1.8, energie=1.1, reichweite=5.0)
    R.lampe(u=K0 + 1.3, y=4.4, energie=1.0, reichweite=4.5)
    o = R.an("F", 4.25)
    zeile(o, [(.60, "lade"), (.60, "spuele"), (.60, "l"), (.60, "r"), (.60, "lade")], "lack_weiss", "marmor_dunkel", "fliesen", [(0, .60, "l"), (.60, .60, "r"), (1.20, .60, "l"), (1.80, .60, "r"), (2.40, .60, "l")])
    zentrifuge(o, 1.45, -.06, .899)
    o.p("vintage_microscope", 2.05, -.30, .899, 170, mass=2.0)
    probenstaender(o, .30, -.20, .899, 1)
    probenstaender(o, 2.45, -.16, .899, 2)
    for x, y, n in ((1.80, -.14, ["_beaker_large"]), (1.72, -.26, ["_beaker_med"]), (2.72, -.20, ["_bottle_dark_b", "_bottle_dark_b_cork"]), (2.82, -.30, ["_bottle_clear_a"]), (.12, -.30, ["_bottle_dark_c", "_bottle_dark_c_lid"])):
        o.p("chemistry_set", x, y, .899, 0, only=n, mass=.3)
    rollhocker(R.frei(K1 - 1.0, 2.7, "S"), 0, 0, "k_taube")
    o = R.an("B", 1.75)
    glasschrank(o, 1.10, 1.85, 5)
    o = R.an("N", K0 + 1.85)
    blutentnahme(o)
    poster(R.an("B", 2.90) if False else R.an("N", K0 + 1.0), "skelett", 0, 1.62) if False else None
    R.bild("N", K0 + 1.85, 1.62, "foto_1", .60, .42)
    # Untersuchung
    R = E.raum("untersuchung", 0, 7.44, B - .02, Y1, "wand_weiss", "linoleum", stuck=.05, vorhang="schal", stoff="stoff_salbei", waende=dict(B="k_nebel"))
    R.lampe(u=1.4, y=9.5, energie=1.0, reichweite=5.0)
    R.lampe(u=3.6, y=9.5, energie=1.0, reichweite=5.0)
    liege(R.frei(1.42, 10.35, "S"), "k_taube") if False else liege(R.frei(1.02, 9.75, "B").neu(0, 0, 0, 0), "k_taube")
    ultraschall(R.an("B", 10.75))
    rollhocker(R.frei(2.30, 10.35, "S"), 0, 0, "k_taube")
    paravent(R.frei(2.05, 8.55, 74))
    o = R.an("F", 11.35)
    zeile(o, [(.60, "lade"), (.60, "spuele"), (.60, "lade")], "lack_weiss", "marmor", "fliesen", [(0, .60, "l"), (.60, .60, "r"), (1.20, .60, "l")])
    o.p("medical_box", .26, -.28, .899, 5, mass=1.0, scale=.85)
    o.p("multi_cleaner_bottle", 1.02, -.12, .899, 0, only=["multi_cleaner_bottle"], mass=.4) if False else o.p("all_purpose_cleaner", 1.12, -.12, .899, 0, mass=.4, scale=.75)
    o.p("medical_tape", 1.45, -.30, .899, 0, mass=.05)
    o.p("medical_tape", 1.52, -.24, .899, 40, mass=.05)
    poster(R.an("S", 1.30), "skelett", 0, 1.62)
    aktenschrank(R.an("S", 2.42), .46, "lack_weiss", 4, 1.0) if False else None
    R.an("N", 4.35).p("wheelchair_01", 0, -.62, 0, 12, scale=.9)
    R.an("N", .75).p("potted_plant_02", 0, -.42, 0, 0, scale=.9)
    # WC
    R = E.raum("wc", B + .12, 7.44, U, Y1, "wand_weiss", "boden_bad", kachel=("fliesen", 1.45), stuck=.04, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wc(R.an("N", 6.01))
    waschbecken(R.an("F", 9.55))
    handtuch(R.an("F", 10.40), "stoff_weiss", .45)
    haltegriff(R.an("N", 6.01))
    R.an("B", 9.2).p("WetFloorSign_01", 0, -.24, 0, 10, mass=1.0)
    R.an("B", 10.2).p("wooden_stool_01", 0, -.30, 0, 0, mass=3.0)


def stethoskop(o, x, y, z):
    def f():
        b = MeshBuilder()
        b.tube(ki.fein([(0, 0, .008), (.05, .10, .006), (.14, .12, .006), (.20, .04, .006), (.16, -.06, .006), (.08, -.10, .006)], 6), .0048, "lack_schwarz", 8)
        for s in (-1, 1):
            b.tube(ki.fein([(.08, -.10, .006), (.05 + s * .03, -.14, .006), (.05 + s * .055, -.20, .006), (.05 + s * .025, -.27, .008)], 4), .0035, "edelstahl", 7)
            ki.ball(b, .05 + s * .025, -.275, .008, .007, .007, .007, "lack_schwarz", 8)
        b.lathe([(.018, .001), (.023, .004), (.023, .010), (.012, .016), (.010, .024), (.001, .025)], 0, 0, "edelstahl", 22)
        return b
    o.fix(piece("stethoskop", f, 0), x, y, z, solid=False)


def haltegriff(o):
    def f():
        b = MeshBuilder()
        b.tube(ki.fein([(.38, 0, .78), (.38, -.10, .78), (.38, -.62, .78), (.38, -.68, .72), (.38, -.62, .66), (.38, 0, .60)], 4), .016, "edelstahl", 12)
        for z in (.78, .60):
            scheibe(b, .035, .006, "edelstahl", .38, 0, z, 90)
        return b
    o.fix(piece("haltegriff", f, 0), 0, -.014)


def kinderecke(R, u, y):
    """Spieltisch, zwei Kinderstühle, Xylophon und Ringpyramide."""
    o = R.frei(u + .20, y - .10, "S")
    o.fix(piece("kindertisch", lambda: ki.tisch(.75, .55, .46, "kiefer", "k_creme"), .001))
    for x, m, a in ((-.05, "k_senf", 0), (.02, "k_taube", math.pi)):
        lose(o, piece("kinderstuhl_" + m, lambda: ki.stuhl(m), .001), x, -.50 if a else .0, 0, a, 1.5) if a else None
    lose(o, piece("ringpyramide", ki.ringpyramide, 0), .22, .10, .461, 0, .3)
    lose(o, piece("holzauto", lambda: ki.holzauto("lack_rot"), 0), -.16, .02, .461, .5, .3)


def blutentnahme(o):
    """Stuhl zur Blutentnahme mit Armauflage."""
    def f():
        b, m = MeshBuilder(), "k_taube"
        polster(b, -.25, -.74, .42, .25, -.24, .53, .035, m, .010)
        an(b, lambda q: polster(q, -.25, -.05, 0, .25, .05, .60, .035, m), 0, -.20, .52, rx=-8)
        for sx in (-1, 1):
            b.tube([(sx * .24, -.70, .02), (sx * .24, -.70, .43)], .015, "edelstahl", 10)
            b.tube([(sx * .24, -.24, .02), (sx * .24, -.24, .50)], .015, "edelstahl", 10)
            b.tube([(sx * .24, -.70, .41), (sx * .24, -.24, .41)], .015, "edelstahl", 10)
            b.tube([(sx * .30, -.62, .41), (sx * .30, -.62, .70)], .012, "edelstahl", 10)
            b.tube([(sx * .24, -.62, .41), (sx * .30, -.62, .41)], .012, "edelstahl", 10)
            polster(b, sx * .34 - .075, -.82, .70, sx * .34 + .075, -.24, .75, .022, m)
            for y in (-.70, -.24):
                b.lathe([(.020, 0), (.020, .025)], sx * .24, y, "gummi", 10)
        return b
    o.fix(piece("entnahmestuhl", f, 0))


def apotheke3(E):
    """3. OG: Zahnarztpraxis. Zwei Behandlungsräume zur Straße, Sterilisation und Dentallabor in der Kammer, Wartezimmer am Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.35, "+", "+", "glas", "lack_petrol"))
    E.wand("y", 5.20, 0, U, E.tuer(2.60, "-", "+", "glas", "lack_petrol"), E.tuer(4.0, "-", "-", "glas", "lack_petrol"))
    E.wand("u", 3.20, T, 5.20)
    E.wand("y", 7.30, 0, U, E.tuer(4.15, "+", "+", "glas", "lack_petrol"), E.tuer(5.75, "+", "-", "tuer", "lack_petrol"))
    E.wand("u", B - .02, 7.44, Y1)
    R = E.raum("empfang", 0, 5.34, U, 7.30, "wand_weiss", "parkett_eiche", stuck=0, waende=dict(B="lack_petrol"))
    for u in (1.1, 3.4, 5.7):
        R.lampe(u=u, y=6.32, energie=.9, reichweite=4.5)
    o = R.frei(1.20, 6.60, "F")
    empfang(o, 1.36, "k_senf", "lack_weiss")
    telefon(o, .34, -.18, .751, math.pi)
    gebiss(o, .30, -.60, 1.10, .9)
    o.p("potted_plant_04", -.45, -.60, 1.102, 0, mass=.6)
    buerostuhl(R.frei(.74, 6.72, "S"), "stoff_senf", 0, 0, 2.4)
    aktenschrank(R.an("B", 5.62), .46, "k_nebel")
    zahnlogo(R.an("B", 6.55), 1.86)
    raumtext(R.an("B", 6.55), "ZAHNÄRZTE AM KAI", .095, 0, -.004, 1.52, "lack_weiss", "PoiretOne", .008)
    schuhbank = R.an("S", 5.75)
    garderobe(schuhbank, .90, 2, 8)
    R.an("N", 2.6).p("modern_wooden_cabinet", 0, -.27, 0, 0, scale=.72)
    R.an("N", 2.6).p("ceramic_vase_03", .55, -.24, .492, 0, mass=1.0)
    prospekte(R.an("N", 2.6), -.30, -.20, .492)
    R.bild("N", 2.6, 1.62, "gemaelde_6", 1.05, .72)
    # Behandlung 1 und 2
    for name, u0, u1, m, wand, st_ in (("behandlung_1", 0, 3.20, "lack_petrol", "k_nebel", "leinen_taube"), ("behandlung_2", 3.34, U, "k_ziegel_hell", "k_creme", "leinen_natur")):
        eins = u0 == 0
        R = E.raum(name, u0, T, u1, 5.20, "wand_weiss", "linoleum", stuck=0, vorhang="rollo", stoff="stoff_weiss", waende=dict(B=wand) if eins else dict(F=wand))
        c = 1.72 if eins else 5.02
        R.lampe(u=c, y=1.55, energie=1.0, reichweite=4.5)
        R.lampe(u=c, y=4.1, energie=1.0, reichweite=4.5)
        o = R.frei(c, 2.42, "S")
        zahnarztstuhl(o, m)
        rollhocker(o, -.80 if eins else -.78, .95, m, .54)
        rollhocker(o, 1.05, .85, m, .50) if not eins else None
        if eins:                                              # Schrankzeile an der Brandwand
            q = R.an("B", 2.90)
            zeile(q, [(.55, "lade"), (.55, "spuele"), (.55, "lade")], "lack_weiss", "marmor", "fliesen", [], d=.42 if False else .50)
            q.p("multi_cleaner_bottle", 1.0, -.10, .899, 0, mass=.4, scale=.8) if False else q.p("all_purpose_cleaner", .96, -.10, .899, 0, mass=.4, scale=.7)
            q.p("medical_tape", .25, -.25, .899, 0, mass=.05)
            gebiss(q, 1.40, -.24, .899, .8)
            fernseher(R.an("B", 1.55), .80, wandhoch=1.62) if False else roentgenbild(R.an("B", 3.72), 1.62)
            poster(R.an("N", 1.05), "zahn", 0, 1.62)
            R.an("N", 1.05).p("side_table_01", -.0, -.26, 0, 0, mass=4.0, scale=.85) if False else glasschrank(R.an("N", 1.72) if False else R.an("N", .55), .80, 1.45, 8) if False else None
            roentgenarm(R.an("F", 3.75), 1.55)
        else:
            q = R.an("F", 3.05)
            zeile(q, [(.60, "lade"), (.60, "spuele"), (.60, "lade")], "lack_weiss", "marmor", "fliesen", [], d=.50)
            q.p("medical_box", 1.50, -.26, .899, 4, mass=1.0, scale=.75)
            roentgenbild(R.an("F", 2.15), 1.62)
            rechner(R.an("F", 2.70), .0, -.10, .899) if False else None
            poster(R.an("N", 5.60), "zahn", 0, 1.62)
            R.an("N", 6.55).p("potted_plant_01", 0, -.38, 0, 0, scale=.9)
            glasschrank(R.an("B", 2.10), .90, 1.85, 9)
            roentgenarm(R.an("B", 3.55), 1.55) if False else None
    # Sterilisation und Labor
    R = E.raum("sterilisation", K0, T, K1, 5.86, "wand_weiss", "linoleum_blau", stuck=0, vorhang="rollo", stoff="stoff_weiss", waende=dict(N="lack_petrol"))
    R.lampe(u=K0 + 1.3, y=1.8, energie=1.1, reichweite=5.0)
    R.lampe(u=K0 + 1.3, y=4.4, energie=1.0, reichweite=4.5)
    o = R.an("F", 4.20)
    zeile(o, [(.60, "l"), (.60, "spuele"), (.60, "lade"), (.60, "lade"), (.60, "r")], "k_nebel", "edelstahl", "fliesen", [(0, .60, "l"), (.60, .60, "r"), (2.40, .60, "r")])
    autoklav(o, 1.55, -.03, .899)
    autoklav(o, 2.12, -.03, .899)
    probenstaender(o, .28, -.22, .899, 4)
    o.p("medical_box", 2.70, -.28, .899, 0, mass=1.0, scale=.75)
    o = R.an("B", 1.95)
    tisch(o.neu(0, -.36), 1.50, .66, .82, "eiche", "lack_anthrazit", True)
    for i in range(3):
        gebiss(o, -.50 + i * .26, -.28, .821, .72)
    o.p("industrial_pipe_lamp", .52, -.16, .821, -30, an="licht", lz=.30, ly=.06, energie=.7, reichweite=3.0, hell=True, solid=False)
    o.p("screwdrivers_02", .20, -.50, .821, 80, solid=False)
    rollhocker(o, -.10, -.98, "k_nebel", .58)
    zahnregal(o)
    R.an("N", K0 + 1.75).p("metal_tool_chest", 0, -.24, 0, 0) if False else aktenschrank(R.an("N", K0 + 1.85), .60, "k_nebel", 4, 1.10)
    R.an("N", K0 + 1.85).p("vintage_microscope", 0, -.30, 1.102, 190, mass=2.0)
    # Wartezimmer am Hof
    R = E.raum("warten", 0, 7.44, B - .02, Y1, "wand_weiss", "parkett_eiche", stuck=0, vorhang="schal", stoff="leinen_senf", waende=dict(B="lack_petrol"))
    R.lampe(u=1.4, y=9.5, energie=1.0, reichweite=5.0)
    R.lampe(u=3.5, y=9.5, energie=1.0, reichweite=5.0)
    sofa(R.an("B", 9.75), 2.40, "stoff_senf", kissen=("stoff_taube", "stoff_weiss"))
    R.teppich(.85, 8.45, 3.05, 11.0, "teppich_blau")
    o = R.frei(1.75, 9.75, "F", .012)
    o.p("coffee_table_round_01", 0, 0, 0, 0, scale=.72)
    zeitschriften(o, .02, .02, .354, 5, 3)
    for y, d in ((9.05, 80), (10.35, 100)):
        R.frei(2.85, y, -d, .012).p("modern_arm_chair_01", 0, 0, 0, 0, scale=.92)
    aq = R.an("F", 9.30)
    aq.fix(piece("aquarium", ki.aquarium, 0), -.49, -.01)
    R.bild("B", 9.75, 1.70, "gemaelde_3", 1.30, .92)
    fernseher(R.an("S", 1.60), 1.10, wandhoch=1.60)
    wasserspender(R.an("F", 10.55))
    kinderecke(R, 3.55, 11.10)
    R.an("N", .55).p("potted_plant_01", 0, -.40, 0, 0, scale=.95)
    # WC
    R = E.raum("wc", B + .12, 7.44, U, Y1, "wand_weiss", "boden_terrazzo", kachel=("fliesen_gruen", 1.45), stuck=0, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wc(R.an("N", 6.01))
    waschtisch(R.an("F", 9.65), .90, "eiche")
    handtuch(R.an("B", 9.65), "stoff_senf", .45)
    R.an("B", 10.5).p("wicker_basket_02", 0, -.24, 0, 90, mass=.8)


def zahnlogo(o, z):
    def f():
        b = MeshBuilder()
        p = [(-.085, .10), (-.10, .03), (-.075, -.03), (-.062, -.12), (-.035, -.13), (-.018, -.06), (0, -.035), (.018, -.06), (.035, -.13), (.062, -.12), (.075, -.03), (.10, .03), (.085, .10), (.045, .125), (0, .105), (-.045, .125)]
        q = [(v.x, v.y + z) for v in ki.smooth([(*a, 0) for a in p + p[:1]], 4)][:-1]
        b.prism(q, [versatz(q[::-1], .012)[::-1] if False else versatz(q, -.012 if False else .012)], .004, .022, front(), "lack_weiss")
        return b
    o.fix(piece(f"zahnlogo_{z}", f, 0), solid=False)


def zahnregal(o, z=1.50):
    """Wandborde mit Gipsmodellen."""
    def f():
        b, r = MeshBuilder(), random.Random(4)
        for j in range(2):
            zz = z + j * .36
            b.box(-.80, -.20, zz, .80, 0, zz + .022, "eiche")
            for s in (-1, 1):
                b.box(s * .70 - .010, -.18, zz - .10, s * .70 + .010, 0, zz, "lack_anthrazit")
            for i in range(9):
                x = -.70 + i * .172 + r.uniform(-.01, .01)
                m = ("papier", "papier_creme", "k_creme", "papier")[r.randint(0, 3)]
                n = 16
                p = [(x + .052 * math.cos(math.pi * k / n), -.055 - .070 * math.sin(math.pi * k / n)) for k in range(n + 1)]
                b.prism(p[::-1] if False else p, [], zz + .022, zz + .050, plan(), m)
                for k in range(11):
                    a = math.pi * (k + .5) / 11
                    b.lathe([(.0060, zz + .050), (.0075, zz + .058), (.0050, zz + .068)], x + .040 * math.cos(a), -.055 - .056 * math.sin(a), m, 7)
                if r.random() < .5:
                    b.box(x - .03, -.126, zz + .028, x + .03, -.1245, zz + .044, "k_senf")
        return b
    o.fix(piece(f"zahnregal_{z}", f, 0), solid=False)


def prospekte(o, x, y, z):
    """Ständer mit Faltblättern."""
    def f():
        b, r = MeshBuilder(), random.Random(5)
        for i in range(4):
            a = -.21 + i * .14
            for j in range(2):
                q = MeshBuilder()
                m = ("k_ziegel", "k_taube", "k_senf", "k_salbei", "lack_petrol", "k_nebel", "lack_wein", "k_creme")[i + j * 4]
                for k in range(3):
                    q.box(-.05, -.0025 * k, 0, .05, -.0025 * k + .0015, .21, m)
                q.box(-.04, -.0056, .15, .04, -.0052, .185, "papier")
                q.box(-.056, -.020, -.008, .056, -.017, .09, "aquariumglas")
                b.add(q, T3(a, .04 + j * .055, .02 + j * .10, rx=-14))
        b.box(-.29, -.02, 0, .29, .15, .012, "aquariumglas")
        b.box(-.29, .13, 0, .29, .137, .33, "aquariumglas")
        return b
    o.fix(piece("prospekte", f, 0), x, y - .05, z, solid=False)


def apotheke4(E):
    """4. OG: Neubauwohnung mit Fitnessraum. Große Wohnküche, Training in der Kammer, Schlafzimmer und Duschbad am Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.35, "+", "+", "glas", "lack_schwarz"))
    E.wand("y", 5.20, 0, U, E.tuer(5.55, "-", "+", "glas", "lack_schwarz"))
    E.wand("y", 7.30, 0, U, E.tuer(4.1, "+", "+", mat="lack_weiss"), E.tuer(5.75, "+", "-", mat="lack_weiss"))
    E.wand("u", B - .02, 7.44, Y1)
    R = E.raum("wohnen", 0, T, U, 5.20, "wand_weiss", "parkett_eiche", stuck=0, vorhang="schal", stoff="leinen_taube", waende=dict(F="k_nacht"))
    R.lampe(u=1.75, y=3.3, energie=1.0, reichweite=5.0)
    R.lampe(u=4.9, y=2.2, energie=1.1, reichweite=5.5)
    R.lampe(u=5.6, y=4.4, energie=.7, reichweite=4.0)
    # Küche
    o = R.an("B", 1.28)
    einbaukuehl(o, "k_nebel", 2.15)
    zeile(o.neu(.60), [(.60, "lade"), (.60, "spuele"), (.60, "gs"), (.60, "herd"), (.60, "l")], "k_nebel", "marmor_dunkel", "marmor_dunkel", [(0, .60, "l"), (.60, .60, "r"), (1.20, .60, "l"), (2.40, .60, "r")])
    haube(o.neu(.60), 2.10, 1.52, .60, 2.54, "lack_schwarz")
    espresso(o, .88, -.10, .899, "lack_schwarz")
    o.p("wooden_cutting_board", 3.32, -.28, .899, 85, mass=.6)
    o.p("food_avocado_01", 3.32, -.24, .937, 80, solid=False)
    q = R.frei(2.12, 4.40, "B")
    zeile(q, [(.60, "lade"), (.60, "lr"), (.60, "lade")], "eiche", "marmor_dunkel", None, insel=True)
    q.p("wooden_bowl_01", .55, -.10, .899, 0, mass=.5)
    for x, y, n in ((.50, -.08, "food_apple_01"), (.60, -.12, "food_lime_01"), (.55, -.03, "food_kiwi_01")):
        q.p(n, x, y, .930, x * 200, solid=False)
    mixer(q, 1.35, -.20, .899)
    for x in (.38, .95, 1.52):
        barhocker(q, x, .56, .3 * (x - .9))
    # Wohnbereich
    sofa(R.frei(3.52, 2.30, "F"), 2.50, "stoff_leinen", 1, kissen=("stoff_taube", "stoff_senf"), fuss="lack_schwarz")
    R.teppich(3.95, .95, 6.35, 3.55, "teppich_blau")
    R.frei(5.45, 2.35, "F", .012).p("modern_coffee_table_02", 0, 0, 0, 0, scale=.72)
    o = R.frei(5.45, 2.35, "F", .012)
    o.p("gamepad", .12, .10, .268, 30, solid=False, scale=.6)
    zeitschriften(o, -.20, -.10, .268, 3, 4)
    o = R.an("F", 2.20)
    fernseher(o, 1.55, 2.10, "eiche")
    o.p("gaming_console", -.60, -.20, .452, 0, mass=1.0, scale=.85) if False else None
    monitorbox(o, 1.28, -.22, 0, 0, .34, .62)
    monitorbox(o, -1.28, -.22, 0, 0, .34, .62)
    R.bild("N", 1.55, 1.55, "gemaelde_6", 1.35, .95)
    bogenlampe(R.frei(3.75, 4.35, "S"))
    R.an("N", 3.05).p("steel_frame_shelves_02", 0, -.27, 0, 0, scale=.95)
    for z, n, k in ((.50, "ceramic_vase_01", .9), (.93, "potted_plant_04", 1.0), (1.36, "ceramic_vase_04", .8), (.07, "wicker_basket_02", 1.0)):
        R.an("N", 3.05).p(n, 0, -.27, z, 20, solid=False, scale=k) if False else None
    R.an("N", 4.42).p("potted_plant_01", 0, -.40, 0, 0)
    # Fitnessraum
    R = E.raum("fitness", K0, T, K1, 5.86, "wand_weiss", "gummi_platten", stuck=0, vorhang="rollo", stoff="stoff_weiss", waende=dict(B="k_nacht"))
    R.lampe(u=K0 + 1.3, y=1.6, energie=1.1, reichweite=5.0)
    R.lampe(u=K0 + 1.3, y=3.6, energie=1.0, reichweite=5.0)
    laufband(R.frei(K0 + .56, 1.72, "S"))
    ergometer(R.frei(K0 + 1.85, 1.50, "S"))
    spiegelwand(R.an("F", 3.75), 2.6, 1.90, .28)
    hantelregal(R.an("F", 3.62))
    hantelbank(R.frei(K0 + 1.18, 3.60, "S"))
    kettlebell(R.an("F", 4.55), 0, -.20, 8, "lack_gelb")
    kettlebell(R.an("F", 4.55), -.30, -.20, 12, "lack_rot")
    boxsack(R.frei(K0 + 1.95, 5.22, "S", E.hoehe - .008))
    gymnastikball(R.an("B", 3.20), -.05, -.33)
    raumtext(R.an("B", 2.55), "NO EXCUSES", .20, 0, -.004, 1.92, "lack_gelb", "BebasNeue", .008)
    R.an("B", 3.55).p("wall_clock", 0, 0, 1.95, mode="wall") if False else None
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_weiss", "parkett_eiche", stuck=0, waende=dict(B="k_nacht"))
    R.lampe(u=1.7, y=6.32, energie=.9, reichweite=4.5)
    R.lampe(u=5.2, y=6.32, energie=.9, reichweite=4.5)
    einbauschrank(R.an("S", 2.10), 2.4, 2.25, "k_nebel")
    o = R.an("N", 1.75)
    o.p("painted_wooden_bench", 0, -.27, 0, 0) if False else sc_bank(o.neu(0, -.20), 1.4)
    schuhe(o, "lack_weiss", -.30, -.22)
    schuhe(o, "leder", .25, -.20)
    garderobe(o, 1.10, 3, 6)
    fahrrad = R.an("B", 6.32)
    R.bild("B", 6.32, 1.60, "foto_3", 1.05, .74)
    R.an("S", 4.25).p("ornate_mirror_01", 0, 0, 1.55, mode="wall", scale=1.6) if False else None
    R.bild("S", 4.10, 1.60, "gemaelde_4", .85, .62)
    R.bild("S", 6.55, 1.60, "foto_0", .42, .58)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "wand_weiss", "parkett_eiche", stuck=0, stoff="leinen_nacht", waende=dict(B="k_taube"))
    R.lampe(energie=1.1)
    bett(R.an("B", 9.75), 1.8, "eiche", "stoff_leinen", 1.0, 8, tisch="side_table_01", th=.55)
    R.teppich(1.15, 8.30, 3.05, 11.2, "wolle_creme")
    einbauschrank(R.an("F", 9.95), 2.4, 2.25, "lack_weiss")
    R.bild("B", 9.75, 1.65, "gemaelde_1", 1.35, .82)
    fernseher(R.an("S", 1.75), 1.00, wandhoch=1.55)
    R.an("N", .55).p("potted_plant_02", 0, -.42, 0, 0, scale=.95)
    R.frei(4.05, 8.10 + 3.05, "S").p("folding_wooden_stool", 0, 0, 0, 0) if False else None
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_weiss", "boden_terrazzo", kachel=("marmor_dunkel", 2.10), stuck=0, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    dusche(R.an("S", U - .022, .014), "l")
    waschtisch(R.an("F", 9.55), 1.0, "eiche")
    wc(R.an("N", 6.01))
    waschmaschine(R.an("B", 9.70))
    R.an("B", 9.70).p("wicker_basket_01", 0, -.30, .852, 0, mass=.6)
    handtuch(R.an("B", 10.75), "stoff_taube")
    badematte(R.frei(6.35, 8.70, "S"), "wolle_creme")


def barhocker(o, x, y, rot=0.0, m="lack_schwarz"):
    """Barhocker mit Schale und Fußring. Front +y zur Theke gedreht über rot."""
    def f():
        b = MeshBuilder()
        b.lathe([(.20, 0), (.205, .008), (.08, .024), (.028, .034), (.026, .56), (.05, .585)], 0, 0, "edelstahl", 28)
        reif(b, [(.150, .225), (.166, .225), (.166, .241), (.150, .241)], "edelstahl")
        for k in range(3):
            a = TAU * k / 3
            b.tube([(.02 * math.cos(a), .02 * math.sin(a), .233), (.155 * math.cos(a), .155 * math.sin(a), .233)], .007, "edelstahl", 8)
        polster(b, -.20, -.19, .585, .20, .19, .655, .030, m, .010)
        def lehne(u, v):
            a = -2.35 + u * 1.56 + HALF * 0
            r = .205
            return r * math.cos(a) * 1.0, -r * math.sin(a) * -1 * 1.0, .66 + v * .17
        ki.slab(b, lambda u, v: (.205 * math.cos(HALF + (u - .5) * 2.1), .205 * math.sin(HALF + (u - .5) * 2.1), .64 + v * .20), 18, 4, .022, m, m)
        return b
    lose(o, piece("barhocker_" + m, f, 0), x, y, 0, rot, 6)


def mixer(o, x, y, z):
    """Standmixer mit grünem Smoothie; E lässt ihn laufen."""
    def f():
        b = MeshBuilder()
        loft(b, [[(p[0], p[1], q) for p in ki.rrect(-a, -a, a, a, .03, 4)] for a, q in ((.095, 0), (.095, .02), (.075, .13), (.055, .15))], "lack_schwarz")
        b.lathe([(.050, .15), (.052, .16), (.068, .34), (.066, .34), (.048, .165)], 0, 0, "aquariumglas", 24)
        b.lathe([(.047, .166), (.060, .285), (.001, .287)], 0, 0, "wasserpflanze_hell", 24)
        b.lathe([(.070, .34), (.070, .355), (.03, .36), (.03, .378), (.001, .38)], 0, 0, "lack_schwarz", 24)
        b.tube(ki.fein([(.060, 0, .31), (.11, 0, .31), (.11, 0, .20), (.055, 0, .19)], 3), .008, "lack_schwarz", 8)
        return b

    def k():
        b = MeshBuilder()
        scheibe(b, .020, .014, "edelstahl", 0, 0, 0, 90)
        return b
    o.fix(piece("mixer", f, 0), x, y, z, solid=False)
    n = o.move(piece("mixerknopf", k, 0), x, y - .086, z + .065, ("kipp", 4))
    o.geraet("klang", n, x, y, z + .1, datei="motor")


def bogenlampe(o):
    """Bogenleuchte mit Marmorfuß; der Schirm schaltet das Licht."""
    def f():
        b = MeshBuilder()
        b.lathe([(.16, 0), (.165, .01), (.165, .055), (.155, .065)], 0, 0, "marmor", 36)
        p = [(1.25 - 1.25 * math.cos(a), 0, .06 + 1.92 * math.sin(a) ** .9 if a > 0 else .06) for a in [math.pi * .56 * i / 26 for i in range(27)]]
        b.tube(p, .011, "edelstahl", 12)
        x, z = p[-1][0], p[-1][2]
        b.tube([(x, 0, z), (x, 0, z - .16)], .004, "lack_schwarz", 6)
        q = MeshBuilder()
        q.lathe([(.03, 0), (.06, -.005), (.13, -.05), (.17, -.13), (.175, -.17), (.170, -.17), (.125, -.055), (.055, -.012), (.028, -.008)], 0, 0, "edelstahl", 34)
        b.add(q, T3(x, 0, z - .15))
        ki.ball(b, x, 0, z - .235, .045, .045, .045, "opalglas", 16)
        return b
    o.fix(piece("bogenlampe", f, 0))
    x = 1.25 - 1.25 * math.cos(math.pi * .56)
    z = .06 + 1.92 * math.sin(math.pi * .56) ** .9
    o.p("wooden_bowl_02", x, 0, z - .19, 0, an="licht", lz=-.10, energie=.8, reichweite=4.0, hell=True, solid=False, scale=.55)


def einbauschrank(o, w=2.4, hh=2.25, m="lack_weiss"):
    """Raumhoher Schrank mit glatten Drehtüren, innen Stange und Fächer. Ursprung Mitte."""
    n = round(w / .60)
    p = w / n
    for i in range(n):
        x = -w / 2 + i * p

        def korpus():
            b = carcass(p, hh, .58, m, shelves=(.12, .86) if i % 2 == 0 else (.18, .34, .50, .66, .82), plinth=.08)
            r = random.Random(i)
            if i % 2 == 0:
                b.tube([(.02, -.29, hh * .82), (p - .02, -.29, hh * .82)], .011, "edelstahl", 10)
                for k in range(5):
                    a = .07 + k * (p - .14) / 4
                    q = r.choice(("stoff_taube", "stoff_weiss", "stoff_ziegel", "k_nacht", "stoff_senf", "leinen_natur"))
                    b.tube([(a, -.29, hh * .82 + .02), (a, -.29, hh * .79), (a, -.10, hh * .75), (a, -.48, hh * .75), (a, -.29, hh * .79)], .004, "eiche", 5)
                    zz = hh * .755
                    b.prism([(-.49, zz - .02), (-.33, zz + .06), (-.25, zz + .06), (-.09, zz - .02), (-.06, zz - .45), (-.12, zz - .46), (-.14, zz - .20), (-.13, zz - .72), (-.45, zz - .72), (-.44, zz - .20), (-.46, zz - .46), (-.52, zz - .45)], [], a - .016, a + .016, side(), q)
            else:
                for s_ in (.18, .34, .50, .66):
                    for k in range(3):
                        polster(b, .06, -.46, hh * s_ + .020 + k * .055, p - .06, -.08, hh * s_ + .072 + k * .055, .020, r.choice(("stoff_weiss", "stoff_taube", "stoff_leinen", "stoff_senf")))
            return b
        o.fix(piece(f"einbau_{m}_{p:.2f}_{hh}_{i % 2}_{i}", korpus, .001), x)
        band = "l" if i % 2 == 0 else "r"
        o.move(piece(f"einbautuer_{m}_{p:.2f}_{hh}_{band}", lambda: griffblatt(p, hh - .08, m, band), .0012), x if band == "l" else x + p, -.58, .08, ("dreh", -92 if band == "l" else 92))


def _zaehler(fn):
    """Objektnummern je Etage versetzt, damit Namen im Haus eindeutig bleiben (sonst findet Godot Hähne und Schalter nicht)."""
    def f(E):
        E.H.n = 1000 * E.k
        fn(E)
    return f


ETAGEN = {("schreiner", 2): schreiner2, ("schreiner", 3): schreiner3, ("brasserie", 2): brasserie2, ("brasserie", 3): brasserie3,
          ("apotheke", 2): apotheke2, ("apotheke", 3): apotheke3, ("apotheke", 4): apotheke4}
PLAN = {k: _zaehler(f) for k, f in ETAGEN.items()}
