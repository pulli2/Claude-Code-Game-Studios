#!/usr/bin/env python3
"""Lageplan des Skigebiets: python3 -I tools/ski_plan.py <hoehen.raw aus ski_hoehen.gd> <projektordner>
Schreibt src/ski/plan.json (Seil, Stützen, Pistenwege, Aufstellung) und assets/ski/piste.raw (Karte für den Geländeshader).
Koordinaten: lokal wie in docs/berge.md (x nach Osten, z talwärts, -z bergauf), y = Welthöhe."""
import json, math, sys
import numpy as np

H = np.fromfile(sys.argv[1], "<f4").reshape(601, 281)
P = sys.argv[2]
B = json.load(open(P + "/assets/berge/berge.json"))
SPUR, SEIL_H, R = 2.8, 4.15, np.random.default_rng(21)


def hoch(x, z):
    i, j = (np.asarray(x, float) + 260) / 2, (np.asarray(z, float) + 1060) / 2
    i, j = np.clip(i, 0, 279.999), np.clip(j, 0, 599.999)
    a, b = i.astype(int), j.astype(int)
    u, v = i - a, j - b
    return (H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v


h1 = lambda x, z: round(float(hoch(x, z)), 3)
# --- Lift -----------------------------------------------------------------------------------------------------------------
A, E = np.array([0.0, -22.0]), np.array([96.0, -742.0])
L = float(np.hypot(*(E - A)))
U = (E - A) / L                                                  # bergauf
Q = np.array([-U[1], U[0]])                                      # nach rechts, wenn man bergauf schaut
ort = lambda s, q=0.0: A + U * s + Q * q
boden = lambda s: max(float(hoch(*ort(s, q))) for q in (-3.4, 0, 3.4))
S = [30, 92, 160, 232, 300, 366, 432, 500, 572, 640, 694]
seil = [[-SPUR, boden(0) + SEIL_H], [13.0, boden(0) + SEIL_H]] + [[s, boden(s) + (7.5 if s in (30, 694) else 10.5)] for s in S] + [[L - 13, boden(L) + SEIL_H], [L + SPUR, boden(L) + SEIL_H]]
seil = np.array(seil)
FREI = 7.4                                                       # Seil über dem Schnee: Sessel 3,7 m, Ski, 3 m Luft
def hang(i):                                                     # Durchhang im Feld i -> i + 1
    a, b = seil[i], seil[i + 1]
    d = np.linspace(0, 1, 40)
    sag = 0.0 if i in (0, len(seil) - 2) else 0.00020 * (b[0] - a[0]) ** 2
    return a[0] + (b[0] - a[0]) * d, a[1] + (b[1] - a[1]) * d - 4 * sag * d * (1 - d)
for _ in range(60):                                              # Stützen erhöhen, bis Freiraum und Auflage stimmen
    fertig = True
    for i in range(1, len(seil) - 2):
        s, y = hang(i)
        k = [q for q in range(40) if s[q] > 20 and s[q] < L - 22]
        fehl = max([boden(s[q]) + FREI - y[q] for q in k], default=0)
        if fehl > 0.02:
            fertig = False
            for q in (i, i + 1):
                if 2 <= q <= len(seil) - 3:
                    seil[q][1] += 0.55 * fehl
    for i in range(2, len(seil) - 2):                            # Seil soll auf die Rollen drücken, nicht abheben
        a, b, c = seil[i - 1], seil[i], seil[i + 1]
        sehne = a[1] + (c[1] - a[1]) * (b[0] - a[0]) / (c[0] - a[0])
        if b[1] < sehne + 0.15 and b[1] - boden(b[0]) < 19:
            seil[i][1], fertig = min(sehne + 0.2, boden(b[0]) + 19), False
    if fertig:
        break
zug = []
for i in range(len(seil) - 1):
    s, y = hang(i)
    n = 2 if i in (0, len(seil) - 2) else max(4, int((s[-1] - s[0]) / 5))
    for d in range(n):
        q = d / n * 39
        k = int(q)
        zug.append([s[k] + (s[k + 1] - s[k]) * (q - k), y[k] + (y[k + 1] - y[k]) * (q - k)])
zug.append(list(seil[-1]))
zug = [q for q in zug if 0 <= q[0] <= L]
zug = [[0.0, seil[0][1]]] + [q for q in zug if q[0] > 0.01] + [[L, seil[-1][1]]]
stuetzen = []
for s, y in seil[2:-2]:
    g = h1(*ort(s))
    m = math.ceil(y + 0.29 - g - 0.42 - 0.02)                     # Kopf sitzt 0,29 m über dem Seil; Fuß 0,42 m über dem Schnee
    stuetzen.append(dict(s=round(float(s), 2), kopf=round(float(y) + 0.29, 3), schaft=int(np.clip(m, 6, 20)), boden=g))
print("Stützen", [(q["s"], q["schaft"], round(q["kopf"] - q["boden"], 1)) for q in stuetzen], "Länge", round(L, 1))

# --- Pisten: Wege, Karte --------------------------------------------------------------------------------------------------
pisten = {}
for n, p in B["pisten"].items():
    q = np.array([[a[0], a[2]] for a in p["punkte"]])
    if n == "blau":
        q = np.vstack([[128, -766], q])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    k = np.arange(0, d[-1], 4.0)
    q = np.c_[np.interp(k, d, q[:, 0]), np.interp(k, d, q[:, 1])]
    for _ in range(3):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    pisten[n] = dict(halb=p["halb"], punkte=[[round(float(x), 2), h1(x, z), round(float(z), 2)] for x, z in q])
nx, nz = 561, 1201
X, Z = np.meshgrid(np.arange(nx) - 260.0, np.arange(nz) - 1060.0)
best, quer, maske, lang = np.full(X.shape, 1e9), np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape)
for n, p in pisten.items():
    q = np.array(p["punkte"])[:, [0, 2]]
    lauf = 0.0
    for a, b in zip(q[:-1], q[1:]):
        x0, x1 = int(max(min(a[0], b[0]) - 34 + 260, 0)), int(min(max(a[0], b[0]) + 34 + 260, nx))
        z0, z1 = int(max(min(a[1], b[1]) - 34 + 1060, 0)), int(min(max(a[1], b[1]) + 34 + 1060, nz))
        w = np.s_[z0:z1, x0:x1]
        r = b - a
        l = np.hypot(*r)
        t = np.clip(((X[w] - a[0]) * r[0] + (Z[w] - a[1]) * r[1]) / l / l, 0, 1)
        dx, dz = X[w] - a[0] - t * r[0], Z[w] - a[1] - t * r[1]
        e = np.hypot(dx, dz)
        f = e / p["halb"]
        besser = f < best[w]
        s = (dx * -r[1] + dz * r[0]) / l
        best[w] = np.where(besser, f, best[w])
        quer[w] = np.where(besser, s, quer[w])
        lang[w] = np.where(besser, lauf + t * l, lang[w])
        lauf += l
        maske[w] = np.maximum(maske[w], np.clip((p["halb"] - 1.5 - e) / 2.5, 0, 1))
dorf = np.zeros(X.shape)                                         # festgetretener Schnee: Dorfplatz und Gipfel
for mx, mz, bx, bz in ((2, 2, 70, 44), (100, -770, 62, 36)):
    dorf = np.maximum(dorf, np.clip((1 - np.hypot(np.maximum(abs(X - mx) - bx + 22, 0), np.maximum(abs(Z - mz) - bz + 22, 0)) / 22) * 1.6, 0, 1))
np.stack([maske, quer, lang, dorf], -1).astype("<f2").tofile(P + "/assets/ski/piste.raw")

# --- Aufstellung: [Teil, x, z, Grad, Höhe über Schnee] -------------------------------------------------------------------
t = []
def st(n, x, z, g=0.0, dy=0.0, kipp=0):
    t.append([n, round(float(x), 2), round(float(z), 2), round(float(g), 1), round(h1(x, z) + dy, 3)] + ([1] if kipp else []))
uw = -math.degrees(math.atan2(U[0], -U[1]))                      # Drehung, mit der -z bergauf zum Lift zeigt
# Pistenränder: Stangen beiderseits alle 28 m, Schild alle 200 m
for n, p in pisten.items():
    q = np.array(p["punkte"])
    for k in range(4, len(q) - 5, 7):
        r = q[k + 1] - q[k - 1]
        c = np.array([-r[2], r[0]]) / math.hypot(r[0], r[2])
        for s in (-1, 1):
            o = q[k][[0, 2]] + c * s * (p["halb"] - 1.0)
            if min(abs((o - A) @ Q - s2 * SPUR) for s2 in (-1, 1)) > 2.5:
                st("rand_" + n, *o)
    for k in range(3, len(q) - 8, 48):
        r = q[k + 1] - q[k - 1]
        c = np.array([-r[2], r[0]]) / math.hypot(r[0], r[2])
        o = q[k][[0, 2]] + c * (p["halb"] + 0.6)
        st("piste_" + n, *o, math.degrees(math.atan2(-r[0], -r[2])))
# Fangnetze: Außenkurven der Pisten und Liftstützen, 3 m je Feld
def netz(pts, teil="netzzaun"):
    pts = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    for k in range(int(d[-1] / 3)):
        o, o2 = ([np.interp(v, d, pts[:, i]) for i in (0, 1)] for v in (k * 3 , k * 3 + 3))
        m = (np.array(o) + o2) / 2
        dy = h1(*o2) - h1(*o)
        t.append([teil, round(float(m[0]), 2), round(float(m[1]), 2), round(math.degrees(math.atan2(-(o2[1] - o[1]), o2[0] - o[0])), 1), round((h1(*o) + h1(*o2)) / 2, 3), round(dy / 3, 4)])
for n, p in pisten.items():
    q = np.array(p["punkte"])
    r = np.gradient(q[:, [0, 2]], axis=0)
    w = np.unwrap(np.arctan2(r[:, 1], r[:, 0]))
    k = np.convolve(np.gradient(w), np.ones(7) / 7, "same")
    i = 3
    while i < len(q) - 12:
        if abs(k[i]) > (0.045 if n != "schwarz" else 0.03) and q[i, 2] < -70:
            j = i
            while j < len(q) - 12 and abs(k[j]) > 0.03 and np.sign(k[j]) == np.sign(k[i]) and j - i < 14:
                j += 1
            if j - i > 4:
                c = np.c_[-r[:, 1], r[:, 0]] / np.hypot(*r.T)[:, None]
                netz(q[i:j, :][:, [0, 2]] - c[i:j] * np.sign(k[i]) * (p["halb"] + 1.6))
                i = j
        i += 1
for q in (-9.5, 9.5):
    netz([ort(16, q), ort(46, q)])
# Tal: Dorfplatz
st("weg_dorf", -9, 16, 0); st("plantafel", -14, 6, 10); st("tafel_einstieg", *ort(11.5, 6.2), uw + 90 + 90); st("tafel_langsam", -30, -40, 180 + 20); st("tafel_langsam", 26, -42, 180 - 20)
for k in range(4):
    st("gatter", *ort(2.2 + k * 1.35, 12.6), uw + 90)
netz([ort(0.8, 12.6), ort(0.8, 7.0)], "holzzaun"); netz([ort(8.2, 12.6), ort(8.2, 21.6)], "holzzaun")
st("kasse", 24, -2, 14); st("stand", 33, 22, -28); st("zielbogen", 34, -49, 20)
for k, (x, z) in enumerate(((27.5, 27.6), (31.2, 30.6), (24.6, 31.4), (36.8, 29.5))):
    st("stehtisch", x, z, k * 70)
for v, (x, z, g) in enumerate(((-27, -6, 90), (-27, 0, 90), (14, 14, 5), (-27, 12, 90), (19, 12, 15), (40, 8, 60))):
    st("skistaender_%d" % (v % 3), x, z, g)
for x, z, g, a in ((-61, -20, 30, "c"), (62, -30, 120, "c"), (66, 14, 80, "c"), (-60, 34, 10, "c"), (-24, 30, 0, "a"), (44, 34, 40, "a"), (12, -44, 0, "b"), (-20, -38, 70, "b"), (46, 14, 0, "b"), (-34, 24, 30, "b"), (8, 40, 0, "a"), (30, 9, 50, "b"), (-70, 6, 80, "a")):
    st("haufen_" + a, x, z, g)
st("schneemann", 12, 26, -30); st("fahne_blau", -31, -16, 80); st("fahne_blau", -31, 22, 80); st("fahne_rot", 17, -6, 20); st("fahne_blau", 9, -5, 20); st("fahne_rot", -52, -38, 0); st("fahne_blau", 52, -42, 0)
for x, z, g in ((-3, 24, 160), (3, 33, 10), (-31, 27, 90), (22, 38, 200)):
    st("bank", x, z, g)
for x, z, g in ((-31, 16.5, 80), (-31.6, 18.0, 60), (9.5, 24, 130), (10.2, 28.6, 20)):
    st("schlitten", x, z, g)
netz([(-66, 38), (-66, 4)], "holzzaun"); netz([(-66, -4), (-66, -30)], "holzzaun");  # dazwischen geht es zum Parkplatz
netz([(70, -26), (70, 36)], "holzzaun"); netz([(-66, 42), (-12, 42)], "holzzaun"); netz([(12, 44), (70, 44)], "holzzaun")
# Gipfel: Hütte bei (66, -751,5), Terrasse nach Süden bis z -744,5
st("weg_gipfel", 84, -765, -30); st("gipfelkreuz", 143, -806, -50); st("tafel_lawine", 136, -794, 0); st("tafel_lawine", 40, -790, 40); st("plantafel", 112, -757, -35)
for x, z, g, v in ((78, -741.6, 0, 0), (81.5, -757, 90, 1), (50, -748, 90, 2), (81.5, -763, 90, 2)):
    st("skistaender_%d" % v, x, z, g)
for x, z, g, a in ((52, -768, 40, "c"), (90, -800, 100, "c"), (146, -770, 80, "c"), (47, -757, 80, "a"), (86, -746, 30, "b"), (120, -748, 0, "a"), (108, -801, 0, "b")):
    st("haufen_" + a, x, z, g)
st("fahne_rot", 88, -748, 30); st("fahne_blau", 122, -760, 0); st("bank", 132, -752, 180); st("bank", 126, -750, 170); st("schlitten", 47.5, -744, 40)
netz([(88, -738), (62, -737), (46, -742)]); netz([(106, -737), (128, -740), (144, -747)])
for k in range(4): # Lawinenverbauung über der blauen Piste und im Kar
    for j in range(3):
        x, z = 30 - k * 13 + j * 4.1, -842 - 6 * k - (k % 2) * 8
        st("lawinenzaun", x, z, 0)
# Terrasse und Dorf: Möbel mit eigener Höhe (Deck 0,45 m), relativ zur Hütte
HX, HZ = 66.0, -751.5
hy = h1(HX, HZ)
for n, x, z, g in (("liege", -7.6, 5.9, 175), ("liege", -6.3, 5.9, 185), ("liege", -5.0, 5.9, 178), ("schirm", -5.6, 3.0, 20), ("schirm", 5.6, 3.6, 5), ("liege", 7.9, 5.6, 170), ("stehtisch", 1.9, 3.5, 0), ("stehtisch", -1.9, 2.0, 60), ("bank", -5.0, .75, 0), ("bank", 5.0, .75, 0)):
    t.append([n, HX + x, HZ + z, g, round(hy + 0.42, 3)])
# Fotomodelle [Name, x, z, Grad, Größe, Höhe]
ding = []
def di(n, x, z, g=0, s=1.0, y=None):
    ding.append([n, round(x, 2), round(z, 2), g, s, round(h1(x, z) if y is None else y, 3)])
for x, z, g in ((-5.4, 3.6, 0), (3.9, 4.6, 90), (6.6, 2.6, 90)):
    di("wooden_picnic_table", HX + x, HZ + z, g, .92, hy + .42)
for x, z, g in ((20, 28, 20), (16.5, 33, 100), (39, 33.5, -30), (-26, 36, 5)):
    di("wooden_picnic_table", x, z, g, .95)
di("stone_fire_pit", 28, 35.5, 0, 1.1); di("wooden_stool_01", 26.2, 36.9, 40, 1.0); di("wooden_stool_01", 30.4, 36.8, 160, 1.0); di("wooden_crate_01", 25.6, 33.9, 250, 0.8)
for x, z, g in ((-32.5, 7, 0), (-11, -4, 90), (14, 5, 0), (37, 14, 30), (-8, 30, 0), (18, 20, 60), (HX - 11.5, HZ + 5, 0), (HX + 12, HZ + 5.5, 0), (108, -752, 0), (50, 28, 0)):
    di("street_lamp_01", x, z, g, 1.0)
di("boulder_01", 57, -4, 30, 1.6); di("boulder_01", 148, -790, 80, 2.2); di("boulder_01", 44, -774, 200, 1.7); di("rusted_spade_01", 24.9, -4.9, 0, 1.0, h1(25, -5) + .55); di("metal_jerrycan", 47.6, -10.6, 40, 1); di("metal_jerrycan", 47.2, -10.2, 100, 1); di("wooden_bucket_01", 12.9, 27.0, 0, .9)
# Fahrzeuge: [Art, Farbe, x, z, Grad]
fahrzeuge = [["schneemobil", "farbe_rot", -33.5, -9.5, 60], ["schneemobil", "farbe_blau", -34.2, -12.2, 64], ["schneemobil", "farbe_gelb", -34.8, -15.0, 58], ["schneemobil", "farbe_schwarz", -35.6, -17.8, 66],
    ["schneemobil", "farbe_orange", 84, -752, 200], ["schneemobil", "farbe_rot", 86.6, -753, 206], ["pistenraupe", "", 54, -14, 200]]
fahrzeuge = [f[:4] + [f[4], h1(f[2], f[3])] for f in fahrzeuge]
# Schneekanonen entlang der Pisten: [Art, x, z, Grad, in Betrieb]
kanonen = []
for n, ks in (("blau", (22, 60, 100, 145, 190, 226)), ("rot", (14, 52, 92, 130, 168))):
    q = np.array(pisten[n]["punkte"])
    for j, k in enumerate(ks):
        k = min(k, len(q) - 4)
        r = q[k + 1] - q[k - 1]
        c = np.array([-r[2], r[0]]) / math.hypot(r[0], r[2])
        s = 1 if j % 2 else -1
        o = q[k][[0, 2]] + c * s * (pisten[n]["halb"] + 1.0)
        kanonen.append(["lanze" if j % 3 == 2 else "kanone", round(float(o[0]), 2), round(float(o[1]), 2), round(math.degrees(math.atan2(c[0] * s, c[1] * s)) + 25 * s, 1), int(j % 2 == 0), h1(*o)])
kanonen += [["kanone", -49, -26, -100, 1, h1(-49, -26)], ["kanone", 57, -36, 60, 0, h1(57, -36)]]
json.dump(dict(laenge=round(L, 4), anfang=list(A), richtung=[round(float(a), 6) for a in U], quer=[round(float(a), 6) for a in Q], grad=round(uw, 4), boden_tal=round(boden(0), 3), boden_berg=round(boden(L), 3),
    seil=[[round(float(a), 3), round(float(b), 3)] for a, b in zug], stuetzen=stuetzen, pisten=pisten, teile=t, dinge=ding, fahrzeuge=fahrzeuge, kanonen=kanonen,
    huette=[HX, hy, HZ, 0], personal=[["huette", "wf_alt", "reden", 2.0, 8.05, 0], ["huette", "wm_gast", "stehen", 4.2, 8.05, 20], ["verleih", "wm_alt", "reden", -1.2, 7.15, 0], ["verleih", "wf_lila", "zuhoeren", -1.3, 5.6, 180], ["verleih", "wm_liftwart", "umschauen", -4.6, 5.9, 180], ["verleih", "wf_gast", "umschauen", 5.4, 4.6, 80]],
    verleih=[-39, h1(-39, 6), 6, 90]), open(P + "/src/ski/plan.json", "w"), separators=(",", ":"))
print("Teile", len(t), "Kanonen", len(kanonen), "Pisten", {n: len(p["punkte"]) * 4 for n, p in pisten.items()})
