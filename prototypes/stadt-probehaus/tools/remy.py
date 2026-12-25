#!/usr/bin/env python3
"""Bewegungen der Hauptfigur Remy (Mixamo) aus den Aufnahmen, gelesen mit tools/mixamo_lesen.gd. tools/remy_bauen.gd macht daraus Clips.
Aufruf: python -I remy.py <mixamo-json> <remy.json>"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gang import aufsetzen, gang, matrix, rx, ry

ORDNER = sys.argv[1] + "/"
d = json.load(open(ORDNER + "Pistol Walk.json"))
r = {k: np.array(o) for k, o in zip(d["namen"], d["ruhe"])}
BEIN = r["Hips"][1]


def quat(m):
    w = [1 + m[0, 0] + m[1, 1] + m[2, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], 1 - m[0, 0] + m[1, 1] - m[2, 2], 1 - m[0, 0] - m[1, 1] + m[2, 2]]
    k = int(np.argmax(w))
    a, b, c, s, t, u = m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], m[0, 1] + m[1, 0], m[0, 2] + m[2, 0], m[1, 2] + m[2, 1]
    q = np.array([(a, b, c, w[0]), (w[1], s, t, a), (s, w[2], u, b), (t, u, w[3], c)][k])
    return [round(float(x), 6) for x in q / np.linalg.norm(q)]


def fuss(e):
    out = []
    for q in ("Left", "Right"):
        k = e["Hips"] @ (r[q + "UpLeg"] - r["Hips"]) + e[q + "UpLeg"] @ (r[q + "Leg"] - r[q + "UpLeg"]) + e[q + "Leg"] @ (r[q + "Foot"] - r[q + "Leg"])
        f, z = r[q + "Foot"], r[q + "ToeBase"]
        out.append([k + e[q + "Foot"] @ np.array([0, -f[1], -0.05 * BEIN]), k + e[q + "Foot"] @ (z * [1, 0, 1] - f), k + e[q + "Foot"] @ (z - f) + e[q + "ToeBase"] @ (r[q + "Toe_End"] * [1, 0, 1] - z)])
    return np.array(out)


b = gang(ORDNER + "Pistol Walk.json", schritt=0.72, aussen=6.0)
lagen = [e for e, _ in b]
aufsetzen(lagen, [(q + "UpLeg", q + "Leg", r[q + "Leg"] - r[q + "UpLeg"], r[q + "Foot"] - r[q + "Leg"]) for q in ("Left", "Right")], lambda i: fuss(lagen[i]), BEIN)
F, n = np.array([fuss(e) for e in lagen]), len(lagen)
tief = F[..., 1].min(2)
hoch = -tief.min(1)
weg = [F[i, q, 1, 2] - F[(i + 1) % n, q, 1, 2] for i in range(n) for q in (0, 1) if (F[i, q, :2, 1] + hoch[i]).max() < 0.02 * BEIN and (F[(i + 1) % n, q, :2, 1] + hoch[(i + 1) % n]).max() < 0.02 * BEIN]
schritt = float(np.median(weg)) * n / BEIN
print("Doppelschritt %.2f Beinlängen, Schlupf" % schritt, np.round((np.array(weg) / np.median(weg) - 1), 2))
D = [{"D": {k: quat(m) for k, m in e.items()}, "ort": [s, float(h) / BEIN, 0.0]} for (e, s), h in zip(b, hoch)]
clips = {"gehen": {"dauer": 1.08, "weg": schritt, "bilder": D + D[:1]}}
for name, datei in (("reden", "Talking"), ("sitzen", "Sitting Idle")):
    a = json.load(open(ORDNER + datei + ".json"))
    h = a["ruhe"][a["namen"].index("Hips")][1]
    clips[name] = {"dauer": (len(a["bilder"]) - 1) / 30.0, "weg": 0.0,
        "bilder": [{"D": dict(zip(a["namen"], q)), "ort": [x / h for x in o[a["namen"].index("Hips")]]} for q, o in a["bilder"]]}

# Stehen und Umschauen: der ruhige Schluss von „Talking“, langsam hin und her, dazu Atmen und Blick (eigene Rechnung).
# „Look Around“ und „Looking Around“ aus Level 4 taugen dafür nicht: Beide sind geduckte Soldaten.
FOLGT = {"Spine": 0.08, "Spine1": 0.18, "Spine2": 0.30, "Neck": 0.62, "Head": 1.0} # Anteil an der Drehung des Blicks


def ruhig(dauer, blick, nick):
    ende, out = clips["reden"]["bilder"], []
    n = int(dauer * 20)
    for i in range(n + 1):
        t = 2 * np.pi * i / n
        x = 100 + 12 * np.sin(t)
        k = int(x)
        A, B = ende[k], ende[k + 1]
        e = {}
        for q in A["D"]:
            u, v = np.array(A["D"][q]), np.array(B["D"][q])
            m = matrix(u * (1 - x + k) + v * np.sign(u @ v) * (x - k))
            f = FOLGT.get(q, 0.30 if any(w in q for w in ("Arm", "Shoulder", "Hand")) else 1.0 if q in ("HeadTop_End", "LeftEye", "RightEye") else 0.0)
            atem = 0.7 * np.sin(2 * np.pi * round(dauer / 4.0) * i / n) if f and f < 0.6 else 0.0
            e[q] = quat(ry(f * blick(t)) @ rx((nick(t) if f >= 0.6 else 0.0) * f - atem) @ m)
        out.append({"D": e, "ort": [float(a * (1 - x + k) + b * (x - k)) for a, b in zip(A["ort"], B["ort"])]})
    return {"dauer": dauer, "weg": 0.0, "bilder": out}


def halten(t, w=2.2): return np.tanh(w * np.sin(t)) / np.tanh(w) # Blick bleibt einen Moment stehen, statt gleichmäßig zu pendeln


clips["stehen"] = ruhig(9.0, lambda t: 13 * halten(t + 0.6) + 4 * np.sin(3 * t), lambda t: 1.5 * np.sin(2 * t))
clips["umschauen"] = ruhig(8.0, lambda t: 58 * halten(t), lambda t: -9 * np.cos(t) ** 2 - 5 * np.sin(t))
json.dump(clips, open(sys.argv[2], "w"))
