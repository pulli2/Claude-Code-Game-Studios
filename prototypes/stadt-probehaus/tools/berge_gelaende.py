"""Formt die Bergkette: python tools/berge_gelaende.py <ausgabe>

Zwei Höhenfelder in lokalen Metern (x Osten, z Süden, Ursprung an der Talstation des Lifts):
  weit   8-m-Raster, die ganze Kette bis zum Horizont, im Süden läuft sie auf 0 m aus
  nah    2-m-Raster, das begehbare Skigebiet
Ablauf: Grundform -> Fluss-Erosion (Stream Power, Braun/Willett) -> Hangrutsch -> Pisten, Bauflächen, Bahntrasse -> Schnee füllt Mulden.
Schreibt nah.npz und weit.npz, tools/berge_backen.gd macht daraus Godot-Ressourcen.
"""
import heapq
import json
import sys

import cv2
import numpy as np
from numba import njit
from scipy import ndimage as nd

AUS = sys.argv[1]
W = dict(x0=-6144.0, z0=-7568.0, s=16.0, nx=769, nz=513)
N = dict(x0=-1024.0, z0=-1424.0, s=2.0, nx=1025, nz=1025)
rng = np.random.default_rng(11)


def gitter(g):
    return np.meshgrid(g["x0"] + g["s"] * np.arange(g["nx"]), g["z0"] + g["s"] * np.arange(g["nz"]))


def rausch(X, Z, laenge, keim, okt=5, gain=0.5, grat=False):
    """Gradientenrauschen; laenge = Wellenlänge der ersten Oktave in m."""
    r = np.random.default_rng(keim)
    out = np.zeros_like(X)
    amp, summe = 1.0, 0.0
    for o in range(okt):
        f = 2.0 ** o / laenge
        w = r.uniform(0, 2 * np.pi, (512, 512))
        ox, oz = r.uniform(0, 400, 2)
        a, b = X * f * (0.8 + 0.0) + Z * f * 0.6 + ox, -X * f * 0.6 + Z * f * 0.8 + oz
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        u, v = a - i, b - j
        su, sv = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)

        def g(di, dj):
            q = w[(j + dj) % 512, (i + di) % 512]
            return np.cos(q) * (u - di) + np.sin(q) * (v - dj)
        n = (g(0, 0) * (1 - su) + g(1, 0) * su) * (1 - sv) + (g(0, 1) * (1 - su) + g(1, 1) * su) * sv
        n = n * 1.5
        out += amp * ((1 - 2 * np.abs(n)) if grat else n)
        summe += amp
        amp *= gain
    return out / summe


def st(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@njit(cache=True)
def erosion(h, hebung, dx, k, m, runden, grund, streu):
    """Fluss-Erosion: Abfluss folgt dem steilsten Nachbarn, Höhen implizit von unten nach oben."""
    nz, nx = h.shape
    n = nz * nx
    dz8 = np.array([-1, -1, -1, 0, 0, 1, 1, 1])
    dx8 = np.array([-1, 0, 1, -1, 1, -1, 0, 1])
    lang = np.array([1.41421, 1.0, 1.41421, 1.0, 1.0, 1.41421, 1.0, 1.41421]) * dx
    f = h.ravel().copy()
    reihe = np.empty(n, np.int64)
    ziel = np.empty(n, np.int64)
    weite = np.empty(n, np.float64)
    for runde in range(runden):
        # Senken füllen und zugleich Reihenfolge und Ziel bestimmen (Priority Flood)
        fertig = np.zeros(n, np.uint8)
        haufen = [(0.0, 0)]
        haufen.pop()
        for i in range(n):
            z, x = i // nx, i % nx
            if grund[z, x]:
                heapq.heappush(haufen, (f[i], i))
                fertig[i] = 1
                ziel[i] = i
        c = 0
        while haufen:
            q, i = heapq.heappop(haufen)
            reihe[c] = i
            c += 1
            z, x = i // nx, i % nx
            for d in range(8):
                a, b = z + dz8[d], x + dx8[d]
                if a < 0 or b < 0 or a >= nz or b >= nx:
                    continue
                j = a * nx + b
                if fertig[j]:
                    continue
                fertig[j] = 1
                if f[j] <= q:
                    f[j] = q + 1e-3
                ziel[j] = i
                weite[j] = lang[d]
                heapq.heappush(haufen, (f[j], j))
        # steilster Abstieg statt Flutrichtung, wo es einen gibt
        for i in range(n):
            if ziel[i] == i:
                continue
            z, x = i // nx, i % nx
            best = 0.0
            for d in range(8):
                a, b = z + dz8[d], x + dx8[d]
                if a < 0 or b < 0 or a >= nz or b >= nx:
                    continue
                j = a * nx + b
                s = (f[i] - f[j]) / lang[d] * streu[(i * 8 + d + runde * 977) % streu.size]
                if s > best and f[j] < f[i]:
                    best = s
                    ziel[i] = j
                    weite[i] = lang[d]
        flaeche = np.full(n, dx * dx)
        ordnung = np.argsort(f)
        for q in range(n - 1, -1, -1):
            i = ordnung[q]
            if ziel[i] != i:
                flaeche[ziel[i]] += flaeche[i]
        for q in range(n):
            i = ordnung[q]
            if ziel[i] == i:
                continue
            g = k * flaeche[i] ** m / weite[i]
            f[i] = (f[i] + hebung[i // nx, i % nx] + g * f[ziel[i]]) / (1 + g)
    return f.reshape(nz, nx)


def rutsch(h, dx, steil, runden):
    """Hangrutsch: zu steile Stufen geben Material nach unten ab."""
    for _ in range(runden):
        for ax, sh in ((0, 1), (1, 1)):
            d = np.diff(h, axis=ax)
            zu = np.clip(np.abs(d) - steil * dx, 0, None) * np.sign(d) * 0.25
            if ax == 0:
                h[:-1] += zu
                h[1:] -= zu
            else:
                h[:, :-1] += zu
                h[:, 1:] -= zu
    return h


# --- Grundform ------------------------------------------------------------------------------------------
GIPFEL = [(240, -1130, 330, 420), (-660, -1350, 210, 480), (1200, -1420, 260, 520)]  # x, z, Zuschlag, Breite: Skiberg und Nachbarn


Y_TAL, Y_BERG = 62.0, 308.0


def fuss(X, Z):
    """Südrand der Berge: spätestens z = 620, dahinter liegt der Flughafen eben."""
    return 612 - 260 * st(-0.25, 0.5, rausch(X, Z * 0.2, 1700, 3, 3)) * st(350, 900, np.abs(X))


def grundform(X, Z):
    """Mittlere Höhe der Gegend; Grate und Täler schneidet erst die Erosion hinein."""
    vx = X + 420 * rausch(X, Z, 2600, 1, 3)
    vz = Z + 420 * rausch(X, Z, 2600, 2, 3)
    h = Y_TAL * st(0, 1, (fuss(X, Z) - Z) / 600) * (1 + 0.9 * rausch(X, Z, 1100, 7, 3) * st(300, 700, np.abs(X)))
    h += 330 * st(-120, -1400, vz) + 420 * st(-1700, -3100, vz) + 330 * st(-3300, -5000, vz)
    h *= 1 + 0.45 * rausch(vx, vz, 2300, 6, 2) * st(150, 400, h)
    # Täler: Autobahn A 8 (flach bis z -110) und Fluss
    h *= st(110, 620, np.hypot(X - 3175, np.clip(-110 - Z, 0, None) * 0.55))
    h *= 0.35 + 0.65 * st(40, 520, np.hypot(X - 1420 + 90 * np.sin(Z / 330), np.clip(-900 - Z, 0, None) * 0.7))
    for x, z, y, b in GIPFEL:
        h += y * np.exp(-1.6 * (np.hypot(X - x, (Z - z) * 1.25) / b) ** 2)
    return h


X, Z = gitter(W)
form = grundform(X, Z)
grund = (Z > fuss(X, Z) - 12) | (form < 0.4)
streu = rng.uniform(0.70, 1.30, 1 << 20)
start = form * 0.25 + st(40, 300, form) * 130 * (rausch(X, Z, 700, 4, 6) + 0.5)
start[grund] = 0
hebung = 0.4 + form / form.max() * 3.2                         # Gleichgewicht aus Hebung und Einschneiden: Form zählt, Höhe wird danach geeicht
roh = start.astype(np.float64)
for k_, r_ in ((0.16, 22), (0.11, 14)):
    roh = erosion(roh, hebung, 16.0, k_, 0.46, r_, grund, streu)
    roh = nd.gaussian_filter(roh, 0.45)
glatt = lambda f: nd.gaussian_filter(f, 34)
weit = roh * 1420 / np.percentile(roh, 99.5)
weit *= np.clip((glatt(form) + 6) / (glatt(weit) + 6), 0.2, 3.0)
weit = rutsch(weit, 16.0, 0.95, 90)
weit = np.where(form < 110, form + (weit - form) * st(10, 110, form) * 0.8, weit)
weit[Z > 621] = 0
# feineres Raster: Rinnen und Felsrippen dazu
W = dict(x0=-6144.0, z0=-7568.0, s=8.0, nx=1537, nz=1025)
grob, (X, Z) = weit, gitter(W)
weit = nd.map_coordinates(grob, [(Z + 7568) / 16, (X + 6144) / 16], order=3, mode="nearest")
gz, gx = np.gradient(nd.gaussian_filter(weit, 2), 8.0)
wild = st(0.25, 0.9, np.hypot(gx, gz)) * st(60, 260, weit)
weit += wild * (34 * rausch(X, Z, 260, 8, 5, 0.55, grat=True) - 4)
fein = erosion(weit.astype(np.float64), np.zeros_like(weit), 8.0, 0.045, 0.42, 5, (Z > 600) | (weit < 0.3), streu)
weit = rutsch(weit + (fein - weit) * st(20, 160, weit), 8.0, 1.25, 30)
weit[Z > 621] = 0
print("weit", weit.min(), weit.max())

if len(sys.argv) > 3:
    gz, gx = np.gradient(weit, 8.0)
    cv2.imwrite(sys.argv[2] + "/weit.png", (np.clip((gx * 0.55 + gz * -0.35 + 0.75) / np.sqrt(1 + gx ** 2 + gz ** 2), 0, 1) * 255).astype("u1"))
    cv2.imwrite(sys.argv[2] + "/weit_h.png", (weit / weit.max() * 255).astype("u1"))
    print(np.percentile(weit, [50, 90, 99, 100]), [int(weit[int((z + 7568) / 8), int((x + 6144) / 8)]) for x, z in ((240, -1130), (0, 0), (100, -770), (0, 600))])
    sys.exit()
# --- Skigebiet --------------------------------------------------------------------------------------------
nX, nZ = gitter(N)


def aus_weit(f, X, Z):
    return nd.map_coordinates(f, [(Z - W["z0"]) / W["s"], (X - W["x0"]) / W["s"]], order=3, mode="nearest")


breit = aus_weit(nd.gaussian_filter(weit, 0.8), nX, nZ)
rand_n = np.minimum.reduce([nX - N["x0"], -N["x0"] - 0 - nX, nZ - N["z0"], N["z0"] + 2048 - nZ])
innen = st(20, 200, rand_n)

# Skihang: eine breite Mulde vom Gipfel zum Dorf, damit Lift und Pisten Platz haben
LIFT = [(0.0, -22.0), (96.0, -742.0)]                          # Mitte der Umlenkscheiben Tal, Berg
kurve = np.interp(-nZ, [-1500, -615, -380, -170, -120, 40, 150, 300, 450, 600, 720, 800, 900, 1010, 1120], [0, 0, 24, 50, 59, 62, 76, 128, 196, 260, 304, 310, 362, 440, 510])
kurve = nd.gaussian_filter1d(kurve, 18, axis=0)
mitte = np.interp(-nZ, [-700, 0, 400, 800, 1200], [0, 10, 40, 110, 260])
ab = np.abs(nX - mitte)
halb = np.interp(-nZ, [-700, -200, 0, 300, 700, 900, 1100], [170, 230, 240, 230, 170, 110, 40])
hang = 1 - st(0.55, 1.75, ab / halb)
hang *= 1 - st(880, 1060, -nZ)
hang *= 1 - st(300, 560, nZ) * 0.9
nah = breit * (1 - hang * innen) + (kurve + 9 * rausch(nX, nZ, 210, 21, 4) * st(-20, 200, -nZ)) * hang * innen
# Kleinformen: Rinnen, Rippen, Felsstufen, je steiler desto rauer
gz, gx = np.gradient(nd.gaussian_filter(nah, 6), 2.0)
steil = np.hypot(gx, gz)
rau = innen * (1 - hang * 0.93)
nah += rau * st(0.3, 0.9, steil) * (15 * rausch(nX, nZ, 120, 22, 6, 0.52, grat=True) + 5 * rausch(nX, nZ, 34, 23, 4, grat=True)) + rau * 3.5 * rausch(nX, nZ, 90, 24, 5)
fein = erosion(nah.astype(np.float64), np.zeros_like(nah), 2.0, 0.020, 0.42, 9, rand_n < 4, streu)
fein = rutsch(fein, 2.0, 1.45, 40)
nah = nah + (fein - nah) * rau
print("nah", nah.min(), nah.max())


# --- Pisten: weiche Bänder entlang Kurven -----------------------------------------------------------------
def zug(p, n=900):
    p = np.array(p, float)
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
    from scipy.interpolate import CubicSpline
    c = CubicSpline(t, p, bc_type="natural")(np.linspace(0, t[-1], n * 2))
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    return np.stack([np.interp(np.linspace(0, l[-1], n), l, c[:, k]) for k in range(2)], 1), l[-1]


PISTEN = {  # Verlauf von oben nach unten, Halbbreite
    "blau": ([(120, -778), (30, -800), (-70, -760), (-150, -650), (-120, -530), (-190, -400), (-150, -270), (-85, -160), (-60, -60), (-38, -18)], 17),
    "rot": ([(128, -770), (190, -700), (205, -590), (160, -470), (175, -340), (130, -210), (70, -100), (36, -20)], 19),
    "schwarz": ([(240, -1000), (150, -930), (195, -850), (150, -790)], 12)}
pisten, s_naht = {}, np.full(nX.shape, 99.0)
staerke = np.zeros(nX.shape)
kerne = {}
for name, (p, hb) in PISTEN.items():
    c, l = zug(p)
    y = nd.map_coordinates(nah, [(c[:, 1] - N["z0"]) / 2, (c[:, 0] - N["x0"]) / 2], order=1)
    y = nd.gaussian_filter1d(y, 45, mode="nearest")
    y = np.minimum.accumulate(y)                              # bergab ohne Gegenhang
    y = nd.gaussian_filter1d(y, 12, mode="nearest")
    kerne[name] = (c, y, hb, l)
for name, (c, y, hb, l) in kerne.items():
    from scipy.spatial import cKDTree
    d, i = cKDTree(c).query(np.stack([nX.ravel(), nZ.ravel()], 1), distance_upper_bound=70)
    i = np.minimum(i, len(c) - 1)
    d = d.reshape(nX.shape)
    i = i.reshape(nX.shape)
    tang = np.gradient(c, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    seite = (nX - c[i, 0]) * tang[i, 1] - (nZ - c[i, 1]) * tang[i, 0]
    k = 1 - st(hb, hb + 26, d)
    k[~np.isfinite(d)] = 0
    nah = nah * (1 - k) + (y[i] * 0.86 + nah * 0.14) * k
    st_ = 1 - st(hb - 1.5, hb + 1.5, np.where(np.isfinite(d), d, 1e3) + 1.2 * rausch(nX, nZ, 26, 31, 3))
    s_naht = np.where(st_ > staerke, seite, s_naht)
    staerke = np.maximum(staerke, st_)
    pisten[name] = dict(punkte=np.round(np.c_[c[::15, 0], y[::15], c[::15, 1]], 2).tolist(), halb=hb, laenge=round(float(l), 1))


# --- Bauflächen -------------------------------------------------------------------------------------------
def platz(cx, cz, bx, bz, y, saum, dreh=0.0):
    global nah, staerke
    a = np.deg2rad(dreh)
    u = (nX - cx) * np.cos(a) + (nZ - cz) * np.sin(a)
    v = -(nX - cx) * np.sin(a) + (nZ - cz) * np.cos(a)
    d = np.hypot(np.clip(np.abs(u) - bx / 2, 0, None), np.clip(np.abs(v) - bz / 2, 0, None))
    k = 1 - st(0, saum, d)
    nah = nah * (1 - k) + y * k


liftweg = np.arctan2(LIFT[1][0] - LIFT[0][0], -(LIFT[1][1] - LIFT[0][1]))
grad = float(np.degrees(liftweg))
platz(0, 0, 150, 92, Y_TAL, 46)                                 # Dorfplatz: Talstation, Skiverleih
platz(0, 92, 118, 42, Y_TAL - 0.6, 40)                          # Bahnhof, Gleis längs x
platz(104, -770, 88, 62, Y_BERG, 34, grad)                      # Bergstation und Hütte
# Bahntrasse: nach Westen, Kehre (Radius 150 m), unter dem Dorf zurück nach Osten bis zum Tunnelmund, 3,6 %
R = 150.0
bahn = [(56 - q, 92.0) for q in np.arange(0, 386, 4.0)]
bahn += [(-330 - R * np.sin(a), 92 + R - R * np.cos(a)) for a in np.linspace(0.02, np.pi - 0.02, 110)]
bahn += [(q, 92 + 2 * R) for q in np.arange(-330, 251, 4.0)]
bahn = np.array(bahn)
lb = np.r_[0, np.cumsum(np.hypot(*np.diff(bahn, axis=0).T))]
yb = Y_TAL - 0.6 - np.clip(lb - 116, 0, None) * 0.036
huegel = 26 * np.exp(-(((nX - 330) / 85) ** 2 + ((nZ - 400) / 75) ** 2))   # Hügel über dem Tunnelmund
nah = nah + huegel
d, i = cKDTree(bahn).query(np.stack([nX.ravel(), nZ.ravel()], 1), distance_upper_bound=70)
i = np.minimum(i, len(bahn) - 1).reshape(nX.shape)
d = d.reshape(nX.shape)
kt = 1 - st(5.5, 34, np.where(np.isfinite(d), d, 1e3))
kt *= 1 - st(249, 253, nX) * (nZ > 300)
nah = nah * (1 - kt) + (yb[i] - 0.55) * kt              # Planum, darauf Schotter und Gleis
trasse = 1 - st(5, 9, np.where(np.isfinite(d), d, 1e3))
# am Rand genau auf das weite Feld einlaufen, damit keine Kante entsteht
rahmen = st(0, 60, rand_n)
nah = aus_weit(weit, nX, nZ) * (1 - rahmen) + nah * rahmen

# --- Schnee ------------------------------------------------------------------------------------------------
GRENZE = 56.0                                                   # Mitte der Schneegrenze in m, Übergang rund 25 m
decke = st(GRENZE - 14, GRENZE + 20, nah)
weich = nd.gaussian_filter(nah, 2.6)
gz, gx = np.gradient(nd.gaussian_filter(nah, 1.5), 2.0)
steil = np.hypot(gx, gz)
liegt = decke * (1 - st(0.75, 1.15, steil))
nah = nah + (weich - nah) * 0.8 * liegt                         # Schnee füllt Rinnen
gz, gx = np.gradient(nah, 2.0)
steil = np.hypot(gx, gz)
kruemm = nah - nd.gaussian_filter(nah, 6)
hohl = np.clip(0.5 - kruemm / 7.0, 0, 1)                        # Mulden 1, Kuppen 0
verdeckt = np.zeros_like(nah)
for s in (3, 8, 20):
    verdeckt += np.clip((nd.gaussian_filter(nah, s) - nah) / (s * 1.1), 0, 1)
ao = 1 - np.clip(verdeckt / 2.2, 0, 0.65)

# --- Wald ---------------------------------------------------------------------------------------------------
achse = np.array(LIFT)
a, b = achse
t = np.clip(((nX - a[0]) * (b[0] - a[0]) + (nZ - a[1]) * (b[1] - a[1])) / ((b - a) ** 2).sum(), 0, 1)
dl = np.hypot(nX - a[0] - t * (b[0] - a[0]), nZ - a[1] - t * (b[1] - a[1]))
wald = st(0.0, 0.42, rausch(nX, nZ, 230, 41, 4) + 0.30 - 0.9 * st(230, 360, nah + 30 * rausch(nX, nZ, 160, 42, 3)))
wald *= 1 - st(0.62, 0.95, steil)
wald *= st(14, 20, dl)
wald *= 1 - np.clip(st(0, 1, nd.gaussian_filter(staerke, 2.5) * 4), 0, 1)
for cx, cz, bx, bz in ((0, 18, 190, 200), (104, -770, 120, 96)):
    wald *= st(0, 14, np.hypot(np.clip(np.abs(nX - cx) - bx / 2, 0, None), np.clip(np.abs(nZ - cz) - bz / 2, 0, None)))
wald *= st(11, 17, np.where(np.isfinite(d), d, 1e3))
print("Wald Anteil", (wald > 0.5).mean(), "steil>1:", (steil > 1).mean())

trasse[(nX > 251) & (nZ > 300)] = 0


def ao_wald(f, s):
    """Verschattung und Waldanteil für das weite Feld."""
    v = sum(np.clip((nd.gaussian_filter(f, q) - f) / (q * s * 0.55), 0, 1) for q in (2, 5, 12))
    gz, gx = np.gradient(nd.gaussian_filter(f, 1), s)
    w = st(0.0, 0.42, rausch(X, Z, 420, 43, 4) + 0.36 - 0.9 * st(230, 380, f + 40 * rausch(X, Z, 300, 42, 3))) * (1 - st(0.7, 1.05, np.hypot(gx, gz))) * st(3, 14, f)
    return 1 - np.clip(v / 2.2, 0, 0.65), w


ao_w, wald_w = ao_wald(weit, 8.0)
null = np.zeros_like(weit)
for name, f, m in (("nah", nah, [staerke, wald, trasse, ao]), ("weit", weit, [null, wald_w, null, ao_w])):
    f.astype("<f4").tofile(f"{AUS}/{name}_h.raw")
    (np.clip(np.stack(m, -1), 0, 1) * 255).astype("u1").tofile(f"{AUS}/{name}_m.raw")
s_naht.astype("<f4").tofile(AUS + "/nah_s.raw")



# --- Bäume: je Baum 16 Werte im Format von MultiMesh.buffer (3x4-Matrix, dann Zufall, Schnee, Zufall, Art) ---------
def baeume(schritt, feld, wald_f, g, kachel, keim, frei):
    r = np.random.default_rng(keim)
    gx_, gz_ = np.meshgrid(np.arange(g["x0"], -g["x0"], schritt), np.arange(g["z0"], 620, schritt))
    x = (gx_ + r.uniform(0, schritt, gx_.shape)).ravel()
    z = (gz_ + r.uniform(0, schritt, gx_.shape)).ravel()
    lies = lambda f: nd.map_coordinates(f, [(z - g["z0"]) / g["s"], (x - g["x0"]) / g["s"]], order=1, mode="nearest")
    ok = (r.uniform(0, 1, x.shape) < lies(wald_f) * 0.93) & frei(x, z)
    y = lies(feld)
    ok &= y > 3
    x, y, z = x[ok], y[ok], z[ok]
    n = len(x)
    art = r.choice(4, n, p=[0.42, 0.32, 0.10, 0.16])
    tief = r.uniform(0, 1, n) > (y - 20) / 60
    art = np.where(tief & (r.uniform(0, 1, n) < 0.45), 2, np.where(~tief & (art == 2), 0, art))
    gr = r.normal(1.0, 0.13, n).clip(0.7, 1.35) * (1 - 0.30 * st(190, 340, y))
    w = r.uniform(0, 2 * np.pi, n)
    c, q = np.cos(w) * gr, np.sin(w) * gr
    schnee = st(GRENZE - 12, GRENZE + 34, y + r.normal(0, 6, n))
    o = np.zeros_like(x)
    b = np.stack([c, o, q, x, o, gr * r.uniform(0.94, 1.08, n), o, y - 0.12, -q, o, c, z, r.uniform(0, 1, n), schnee, r.uniform(0, 1, n), art / 4.0], 1)
    kx, kz = ((x - g["x0"]) // kachel).astype(int), ((z - g["z0"]) // kachel).astype(int)
    k = kz * 1000 + kx
    o = np.argsort(k, kind="stable")
    k, erste = np.unique(k[o], return_index=True)
    return b[o].astype("<f4"), [[int(i), int(a)] for i, a in zip(k, erste)]


b1, k1 = baeume(6.2, nah, wald, N, 128, 51, lambda x, z: np.ones_like(x, bool))
b2, k2 = baeume(15.0, weit, wald_w, W, 512, 52, lambda x, z: ~((np.abs(x) < 1024) & (z > -1424)) & (z > -5200))
b1.tofile(AUS + "/nah_b.raw")
b2.tofile(AUS + "/weit_b.raw")
print("Bäume", len(b1), len(b2))
json.dump(dict(lift=[[LIFT[0][0], Y_TAL, LIFT[0][1]], [LIFT[1][0], Y_BERG, LIFT[1][1]]], grenze=GRENZE, pisten=pisten, nah=N, weit=W, baeume_nah=k1, baeume_weit=k2,
               bahn=[[round(float(q[0]), 1), round(float(h), 2), round(float(q[1]), 1)] for q, h in zip(bahn[::5], yb[::5])]), open(AUS + "/berge.json", "w"))
if len(sys.argv) > 2:                                           # Schummerungsbild zur Kontrolle
    for n, f, s in (("nah", nah, 2.0), ("weit", weit, 8.0)):
        gz, gx = np.gradient(f, s)
        q = 1 / np.sqrt(1 + gx ** 2 + gz ** 2)
        l = np.clip((gx * 0.55 + gz * -0.35 + 0.75) * q, 0, 1)
        bild = np.stack([l, l, l], -1) * 255
        if n == "nah":
            bild[..., 0] = bild[..., 0] * (1 - 0.5 * staerke)
            bild[..., 1] = bild[..., 1] * (1 - 0.0 * wald)
            bild[..., 2] = bild[..., 2] * (1 - 0.6 * wald)
        cv2.imwrite(sys.argv[2] + f"/{n}.png", bild[..., ::-1].astype("u1"))
    print("Lifthöhen", [round(float(np.interp(0, [0], [0]) + nah[int((zz + 1424) / 2), int((xx + 1024) / 2)])) for xx, zz in [(0 + 96 * q, -22 - 720 * q) for q in np.linspace(0, 1, 9)]])
