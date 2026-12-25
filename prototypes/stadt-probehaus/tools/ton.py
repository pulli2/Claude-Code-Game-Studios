# ton.py zeitplan.json aus.wav   Geräusche zum Film: Stadt, Brunnen, Schritte, vorbeifahrende Autos; mit Innenräumen (innen, teile, ereignis) auch Halle, Tür, Aufzug und Wind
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
fest = []; SL = np.zeros(N); SR_ = np.zeros(N) # Schritte getrennt, weil sie drinnen nicht gedämpft werden
for s in sorted(p["schritte"]):
    if not fest or s - fest[-1] > .18: fest.append(s)
for s in fest:
    n = int(.16 * SR); i = int(s * SR)
    if i + n >= N: continue
    q = np.arange(n) / SR; k = rng.uniform(.8, 1.15)
    x = band(n, 90, 420) * np.exp(-q * 55) * .10 + band(n, 1200, 4200) * np.exp(-q * 85) * .030 + np.roll(band(n, 900, 5000) * np.exp(-q * 60) * .014, int(.045 * SR)) * (q > .045)
    SL[i:i + n] += x * k; SR_[i:i + n] += x * k * .93
for a in p["autos"]: # je Auto [[zeit, abstand, seite, tempo], ...]
    z = np.array(a)
    d = np.interp(t, z[:, 0], z[:, 1], left=200, right=200); v = np.interp(t, z[:, 0], z[:, 3]); s = np.interp(t, z[:, 0], z[:, 2])
    lau = 1 / (1 + (d / 5.0) ** 2)
    if lau.max() < .02: continue
    roll = band(N, 250, 1600, .3) * np.clip(v / 11.5, 0, 1.2) ** 1.5
    ph = 2 * np.pi * np.cumsum(28 + v * 4.2) / SR; mot = (np.sin(2 * ph) * .5 + np.sin(4 * ph + .5) * .3 + np.sin(6 * ph) * .15) * .6
    x = (roll * .16 + mot * .05) * lau
    L += x * np.sqrt((1 - s) / 2); R += x * np.sqrt((1 + s) / 2)
if "innen" in p:
    zeiten = p["ereignis"]; teil = {q[0]: q for q in p["teile"]}
    def dumpf(x, hz):
        f = np.fft.rfftfreq(N, 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 2), N)
    def huelle(von, bis, blende=.5): return np.clip((t - von) / blende, 0, 1) * np.clip((bis - t) / blende, 0, 1)
    def hin(x, zeit, laut):
        i = int(zeit * SR); n = min(len(x), N - i)
        if n > 0: SL[i:i + n] += x[:n] * laut; SR_[i:i + n] += x[:n] * laut
    kab = teil["kabine"]; ter = teil["terrasse"][1]
    i = np.maximum(kurve(p["innen"]) * (t < ter), huelle(kab[1], ter, .2)) # 0 draußen, 1 drinnen
    offen = 1 - .55 * huelle(zeiten["tuer_auf"], zeiten["tuer_zu"] + .6, .6) # offene Tür lässt die Stadt herein
    i = np.clip(i, 0, 1) ** offen
    oben = np.clip((t - ter) / .3, 0, 1) # 120 m über der Straße: Stadt nur noch als fernes Rauschen, dazu Wind
    L = L * (1 - i) * (1 - .8 * oben) + dumpf(L, 260) * i * .30 + dumpf(L, 500) * oben * .35
    R = R * (1 - i) * (1 - .8 * oben) + dumpf(R, 260) * i * .30 + dumpf(R, 500) * oben * .35
    boe = 1 + .45 * np.sin(t * .9) * np.sin(t * .31 + 1) + .2 * np.sin(t * 2.3)
    L += band(N, 110, 620, .4) * .034 * boe * oben; R += band(N, 110, 620, .4) * .034 * boe * oben
    luft = band(N, 60, 380, .5) * .006 * i; L += luft; R += luft
    # Nachhall der Marmorhalle: abklingendes Rauschen, 1,3 s
    n = int(1.3 * SR); q = np.arange(n) / SR; halle = huelle(zeiten["tuer_auf"] + .8, kab[1] + .6, .8)
    def hall(x):
        h = band(n, 250, 2600) * np.exp(-q * 5.2) * (q > .012); h /= np.sqrt((h ** 2).sum()); m = N + n
        return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:N]
    # Türen: Luftzug und weicher Anschlag; Aufzug: Gong, Schiebetür, Motor
    def zug(d, lo, hi): m = int(d * SR); return band(m, lo, hi) * np.sin(np.pi * np.arange(m) / m) ** 1.5
    def stoss(): m = int(.25 * SR); q = np.arange(m) / SR; return band(m, 60, 420) * np.exp(-q * 32)
    def gong(hz): m = int(1.6 * SR); q = np.arange(m) / SR; return sum(np.sin(2 * np.pi * hz * k * q) * a * np.exp(-q * (3 + k)) for k, a in ((1, 1), (2.01, .35), (3.02, .12))) * np.minimum(1, q / .004)
    hin(zug(1.2, 200, 1800), zeiten["tuer_auf"], .016); hin(zug(1.2, 200, 1500), zeiten["tuer_zu"], .012); hin(stoss(), zeiten["tuer_zu"] + 1.15, .06)
    for name, klang in (("lift_auf", 880), ("lift_zu", 0), ("oben_auf", 880), ("oben_zu", 0)):
        if klang: hin(gong(klang), zeiten[name] - .5, .050)
        hin(zug(1.3, 180, 2400), zeiten[name], .016); hin(stoss(), zeiten[name] + 1.25, .035)
    SL += hall(SL * halle) * .55; SR_ += hall(SR_ * halle) * .55
    fahrt = huelle(zeiten["lift_zu"] + 1.2, ter + .1, .5)
    m = (np.sin(2 * np.pi * 58 * t) * .5 + np.sin(2 * np.pi * 116 * t + .4) * .3 + np.sin(2 * np.pi * 174 * t) * .1) * .040 + band(N, 80, 700, .4) * .010
    L += m * fahrt; R += m * fahrt
L += SL; R += SR_
aus = np.stack([L, R], 1); aus *= np.minimum(1, np.minimum(t / 1.0, (T - t) / 1.8))[:, None]
aus *= .85 / np.abs(aus).max()
with wave.open(sys.argv[2], "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(aus, -1, 1) * 32767).astype("<i2").tobytes())
