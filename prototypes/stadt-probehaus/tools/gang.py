"""Gemeinsames für tools/menschen.py und tools/remy.py: Gehen aus der Mixamo-Aufnahme „Pistol Walk“: Beine, Füße und Becken aus der Aufnahme, der Oberkörper neu.
Die Aufnahme geht geradeaus und mit vollen Schritten, hält aber eine Pistole; Rumpf und Arme werden deshalb als lockeres
Pendel zum gegenüberliegenden Bein gerechnet. Ergebnis je Bild: Weltdrehung jedes Mixamo-Knochens gegen die T-Haltung."""
import json
import numpy as np

S = np.diag([-1.0, 1, 1])


def dreh(achse, grad):
    a = np.asarray(achse, float) / np.linalg.norm(achse)
    t = np.radians(grad)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def rx(g): return dreh((1, 0, 0), g)
def ry(g): return dreh((0, 1, 0), g)
def rz(g): return dreh((0, 0, 1), g)


def matrix(q):
    x, y, z, w = np.asarray(q) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def ortho(m):
    u, _, v = np.linalg.svd(m)
    return u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v


def misch(a, b, t): return ortho((1 - t) * a + t * b)


def neige(m, v=(0, -1, 0)):
    """Winkel eines hängenden Knochens nach vorn, in Grad."""
    r = m @ np.asarray(v, float)
    return np.degrees(np.arctan2(r[2], -r[1]))


BEINE = ("UpLeg", "Leg", "Foot", "ToeBase")


def gang(datei, n=32, schritt=0.80, arm=1.0, vor=2.0, breite=0.0, aussen=7.0):
    """n Bilder eines Doppelschritts. schritt: Anteil der aufgenommenen Schrittweite, arm: Armschwung, vor: Oberkörper nach vorn (Grad),
    breite: Beine auseinander (Grad), aussen: Fußspitzen nach außen (Grad)."""
    d = json.load(open(datei))
    nr, bilder = {k: i for i, k in enumerate(d["namen"])}, d["bilder"][:-1] # letztes Bild = erstes
    m = len(bilder)
    roh = {k: [matrix(b[0][nr[k]]) for b in bilder] for k in ["Hips"] + [q + b for q in ("Left", "Right") for b in BEINE]}
    # links und rechts mitteln, einen halben Doppelschritt versetzt: nimmt die Schräghaltung des Schützen heraus
    glatt = {"Hips": [misch(roh["Hips"][i], S @ roh["Hips"][(i + m // 2) % m] @ S, 0.5) for i in range(m)]}
    for b in BEINE:
        glatt["Left" + b] = [misch(roh["Left" + b][i], S @ roh["Right" + b][(i + m // 2) % m] @ S, 0.5) for i in range(m)]
        glatt["Right" + b] = [S @ glatt["Left" + b][(i + m // 2) % m] @ S for i in range(m)]

    def hole(k, x):
        x %= m
        i = int(x)
        return misch(glatt[k][i], glatt[k][(i + 1) % m], x - i)
    mitte = {k: ortho(sum(v)) for k, v in glatt.items()}
    for k in mitte: # kleinere Schritte, aber der aufgesetzte Fuß bleibt flach
        if k.endswith(("Foot", "ToeBase")):
            mitte[k] = ry(np.degrees(np.arctan2(mitte[k][0, 2], mitte[k][2, 2])))
    # Pendel der Arme: Grundschwingung des Oberschenkels
    w = np.array([neige(x) for x in glatt["LeftUpLeg"]])
    f = np.fft.rfft(w)[1] / m * 2
    phase = np.angle(f)
    out = []
    for i in range(n):
        x = i / n * m
        t = 2 * np.pi * i / n
        e = {}
        for q, s in (("Left", 1), ("Right", -1)):
            for b in BEINE:
                k = q + b
                g = misch(mitte[k], hole(k, x), schritt)
                # Knochen in die Laufrichtung drehen: Die Aufnahme setzt die Füße schräg
                y = np.degrees(np.arctan2(mitte[k][0, 2], mitte[k][2, 2]))
                e[k] = rz(breite * s) @ ry(aussen * s - y) @ g
        links = np.cos(t + phase) # +1: linkes Bein vorn
        H = mitte["Hips"]
        becken = ry(-5.0 * links * schritt) @ rz(2.2 * np.sin(t + phase)) @ rx(neige(H) * -0.35)
        brust = ry(5.5 * links * arm) @ rz(-1.2 * np.sin(t + phase)) @ rx(vor)
        e["Hips"] = becken
        for k, a in (("Spine", 0.3), ("Spine1", 0.65), ("Spine2", 1.0)):
            e[k] = misch(becken, brust, a)
        e["Neck"] = misch(brust, rx(vor * 0.5), 0.6)
        e["Head"] = misch(brust, rx(1.5 + 0.8 * np.cos(2 * t + 2 * phase)), 0.9)
        for q, s in (("Left", 1), ("Right", -1)):
            vorn = -links * s # Arm schwingt gegen das Bein derselben Seite
            spaet = -np.cos(t + phase - 0.45) * s # der Unterarm folgt etwas später
            ober = -2.0 + 17.0 * vorn * arm
            beuge = 17.0 + 9.0 * spaet * arm
            haengt = rz(-83.0 * s) # aus der T-Haltung nach unten: Daumen vorn, Handfläche zum Körper
            e[q + "Shoulder"] = brust @ ry(-3.0 * vorn * s * arm) @ rz(-3.0 * s)
            e[q + "Arm"] = ry(4.0 * links * arm) @ rx(-ober) @ haengt @ dreh((s, 0, 0), 0)
            e[q + "ForeArm"] = ry(4.0 * links * arm - 10.0 * s) @ rx(-ober - beuge) @ haengt
            e[q + "Hand"] = ry(4.0 * links * arm - 16.0 * s) @ rx(-ober - beuge * 0.9 - 4.0) @ haengt
            for finger, r in (("Index", 0.75), ("Middle", 0.95), ("Ring", 1.1), ("Pinky", 1.2)):
                for j, w0 in ((1, 16), (2, 40), (3, 58)):
                    e[f"{q}Hand{finger}{j}"] = e[q + "Hand"] @ rz(-w0 * r * s)
            for j, w0 in ((1, 6), (2, 14), (3, 24)):
                e[f"{q}HandThumb{j}"] = e[q + "Hand"] @ dreh((0, s, 0.3 * s), w0)
        seite = 0.018 * np.sin(t + phase) # Hüfte über das Standbein, in Beinlängen
        out.append((e, seite))
    return out


def aufsetzen(lagen, beine, fuss, bein, ferse=0.997):
    """Setzt die Füße sauber auf und legt die Hüfte auf eine weiche Welle; die Knie gleichen den Rest aus.
    lagen: je Bild {Knochen: Weltdrehung}, wird geändert; beine: [(Oberschenkel, Unterschenkel, a, b)] für links und rechts;
    fuss(i): Fußpunkte [Bein, Ferse/Ballen/Zehen, xyz] bei Hüfthöhe 0."""
    n = len(lagen)
    for _ in range(4):
        F = np.array([fuss(i) for i in range(n)])
        tief = F[..., 1].min(2)
        hoch = -tief.min(1)
        frei = tief + hoch[:, None] # Luft unter jedem Fuß
        zurueck = F[..., 1, 2] - np.roll(F[..., 1, 2], -1, 0)
        # Ein Fuß, der schon mit dem Boden nach hinten zieht, steht auch: sonst schwebt der vordere Fuß nach dem Auftreten noch in der Luft
        w = np.clip((zurueck / np.median(zurueck[frei < 0.0045 * bein]) - 0.35) / 0.4, 0, 1) * np.clip((0.1 * bein - frei) / (0.033 * bein), 0, 1)
        w = (np.roll(w, 1, 0) + 2 * w + np.roll(w, -1, 0)) / 4
        # Hüfte: am tiefsten, wenn beide Füße am weitesten auseinander stehen, und so hoch, dass die stehenden Beine gerade noch reichen
        weit = np.fft.fft(abs(F[:, 0, 1, 2] - F[:, 1, 1, 2]))[2]
        hub = -0.017 * bein * np.cos(4 * np.pi * np.arange(n) / n + np.angle(weit))
        grenze = []
        for i, e in enumerate(lagen):
            for k, (ober, unter, a, b) in enumerate(beine):
                y, z = (e[ober] @ a + e[unter] @ b)[1:]
                if w[i, k] > 0.5 or frei[i, k] < 0.0045 * bein:
                    grenze.append(hoch[i] - hub[i] - frei[i, k] * w[i, k] + np.sqrt(max(0.0, (ferse * (np.linalg.norm(a) + np.linalg.norm(b))) ** 2 - z * z)) + y)
        neu = hub + np.quantile(grenze, 0.08)
        for i, e in enumerate(lagen):
            for k, (ober, unter, a, b) in enumerate(beine):
                knie(e, ober, unter, a, b, hoch[i] - neu[i] - frei[i, k] * w[i, k])


def knie(e, ober, unter, a, b, dy):
    """Beugt Hüfte und Knie so, dass der Fuß am Bein (Knochen a und b) um dy höher steht, ohne den Fuß vor- oder zurückzusetzen."""
    soll = (e[ober] @ a + e[unter] @ b)[1:] + [dy, 0]
    lang, ist = np.linalg.norm(a) + np.linalg.norm(b), np.linalg.norm(soll)
    soll = soll * min(1.0, 0.998 * lang / ist)
    for _ in range(12):
        u, w = e[ober] @ a, e[unter] @ b
        J = np.array([[-u[2], -w[2]], [u[1], w[1]]]) # Drehung um die Querachse
        x = np.clip(np.linalg.solve(J.T @ J + 1e-5 * lang ** 2 * np.eye(2), J.T @ (soll - (u + w)[1:])), -0.1, 0.1)
        e[ober], e[unter] = rx(np.degrees(x[0])) @ e[ober], rx(np.degrees(x[1])) @ e[unter]
