# ton.py zeitplan.json aus.wav   Geräusche zum Film: Stadt, Brunnen, Schritte, vorbeifahrende Autos
import json, sys, wave
import numpy as np
SR = 44100
p = json.load(open(sys.argv[1])); T = p["dauer"]; N = int(T * SR); t = np.arange(N) / SR
rng = np.random.default_rng(5)
def band(n, lo, hi, exp=0.0):
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n))
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4) / np.maximum(f, 20) ** exp
    x = np.fft.irfft(s * g, n); return x / np.sqrt(np.mean(x ** 2))
def kurve(paare): z = np.array(paare); return np.interp(t, z[:, 0], z[:, 1])
L = band(N, 40, 320, .5) * .030 + band(N, 300, 1500, .5) * .006; R = band(N, 40, 320, .5) * .030 + band(N, 300, 1500, .5) * .006
schwell = 1 + .25 * np.sin(t * .37) + .15 * np.sin(t * .83 + 1); L *= schwell; R *= schwell
b = np.array(p["brunnen"]); g = np.interp(t, b[:, 0], 1 / (1 + (b[:, 1] / 3.0) ** 2)); pan = np.interp(t, b[:, 0], b[:, 2])
w = band(N, 900, 7000) * (1 + .4 * band(N, 2, 14))
L += w * g * .075 * np.sqrt((1 - pan) / 2); R += w * g * .075 * np.sqrt((1 + pan) / 2)
fest = []
for s in sorted(p["schritte"]):
    if not fest or s - fest[-1] > .18: fest.append(s)
for s in fest:
    n = int(.16 * SR); i = int(s * SR)
    if i + n >= N: continue
    q = np.arange(n) / SR; k = rng.uniform(.8, 1.15)
    x = band(n, 90, 420) * np.exp(-q * 55) * .10 + band(n, 1200, 4200) * np.exp(-q * 85) * .030 + np.roll(band(n, 900, 5000) * np.exp(-q * 60) * .014, int(.045 * SR)) * (q > .045)
    L[i:i + n] += x * k; R[i:i + n] += x * k * .93
for a in p["autos"]: # je Auto [[zeit, abstand, seite, tempo], ...]
    z = np.array(a)
    d = np.interp(t, z[:, 0], z[:, 1], left=200, right=200); v = np.interp(t, z[:, 0], z[:, 3]); s = np.interp(t, z[:, 0], z[:, 2])
    lau = 1 / (1 + (d / 5.0) ** 2)
    if lau.max() < .02: continue
    roll = band(N, 250, 1600, .3) * np.clip(v / 11.5, 0, 1.2) ** 1.5
    ph = 2 * np.pi * np.cumsum(28 + v * 4.2) / SR; mot = (np.sin(2 * ph) * .5 + np.sin(4 * ph + .5) * .3 + np.sin(6 * ph) * .15) * .6
    x = (roll * .16 + mot * .05) * lau
    L += x * np.sqrt((1 - s) / 2); R += x * np.sqrt((1 + s) / 2)
aus = np.stack([L, R], 1); aus *= np.minimum(1, np.minimum(t / 1.0, (T - t) / 1.8))[:, None]
aus *= .85 / np.abs(aus).max()
with wave.open(sys.argv[2], "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(aus, -1, 1) * 32767).astype("<i2").tobytes())
