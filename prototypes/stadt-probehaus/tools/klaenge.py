"""Erzeugt die Geräusche der Wohnungen (eigene Arbeit, keine fremden Aufnahmen): python tools/klaenge.py <assets/klang>"""
import sys
import wave

import numpy as np

SR = 32000
R = np.random.default_rng(7)


def band(n, lo, hi):
    """Rauschen im Frequenzband, nahtlos schleifbar."""
    f = np.fft.rfftfreq(n, 1 / SR)
    s = np.fft.rfft(R.standard_normal(n))
    s *= np.exp(-np.maximum(0, lo - f) / (lo * .3)) * np.exp(-np.maximum(0, f - hi) / (hi * .3))
    x = np.fft.irfft(s, n)
    return x / np.abs(x).max()


def save(out, name, x, peak=.8):
    x = x / np.abs(x).max() * peak
    with wave.open(f"{out}/{name}.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def blasen(n, rate, lo, hi):
    """Tropfen und Blasen: kurze, steigende Sinustöne."""
    x = np.zeros(n)
    for _ in range(int(rate * n / SR)):
        d = int(SR * R.uniform(.008, .03))
        i = R.integers(0, n)
        t = np.arange(d) / SR
        f = R.uniform(lo, hi)
        s = np.sin(2 * np.pi * (f * t + f * 6 * t * t)) * np.exp(-t * R.uniform(120, 260)) * R.uniform(.2, 1)
        np.add.at(x, (i + np.arange(d)) % n, s)
    return x


def saite(f, sec, hart=.5):
    """Gezupfte Saite (Karplus-Strong) mit weichem Anschlag, klingt wie ein gedämpftes Klavier."""
    n, p = int(SR * sec), int(SR / f)
    b = np.convolve(R.uniform(-1, 1, p), np.ones(5) / 5, "same") * hart + np.sin(2 * np.pi * np.arange(p) / p) * (1 - hart)
    y = np.empty(n + p)
    y[:p] = b
    for i in range(p, n + p, p):                              # blockweise statt Abtastwert für Abtastwert
        v = y[i - p:i]
        w = .996 * (.5 * v + .5 * np.roll(v, 1))
        y[i:i + p] = w[: len(y[i:i + p])]
    return y[:n] * np.minimum(1, np.arange(n) / 60) * np.exp(-np.arange(n) / SR * 1.1)


def main(out):
    t = np.arange(int(SR * .05)) / SR
    save(out, "klick", np.exp(-t * 420) * band(len(t), 1800, 6000) + .6 * np.exp(-t * 260) * np.sin(2 * np.pi * 950 * t), .45)
    n = SR * 3
    save(out, "wasser", .5 * band(n, 500, 3200) + .5 * blasen(n, 260, 500, 1600), .5)
    save(out, "dusche", band(n, 1500, 8000) + .25 * blasen(n, 300, 900, 2600), .5)
    n = int(SR * 6.5)
    t = np.arange(n) / SR
    env = np.interp(t, [0, .15, .5, 2.2, 3.2, 6.2, 6.5], [0, .5, 1, .8, .25, .12, 0])
    save(out, "spuelung", env * (.7 * band(n, 180, 1500) + .3 * band(n, 1500, 4000)) + .5 * env * blasen(n, 90, 160, 480), .6)
    t = np.arange(int(SR * .22)) / SR
    save(out, "holz", np.exp(-t * 38) * (np.sin(2 * np.pi * 170 * t) + .5 * np.sin(2 * np.pi * 310 * t)) + .4 * np.exp(-t * 160) * band(len(t), 300, 1800), .5)
    # Radio: langsamer Walzer in F, drei Stimmen, eigene Melodie
    m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = .46
    bars = [(41, (57, 60, 65)), (38, (57, 62, 65)), (43, (58, 62, 67)), (36, (58, 60, 64)), (41, (57, 60, 65)), (46, (58, 62, 65)), (36, (58, 60, 64)), (41, (57, 60, 65))]
    mel = [72, None, 69, 74, None, 72, 70, 69, 67, 76, None, 72, 77, None, 76, 74, 72, 70, 72, 70, 67, 69, None, None]
    n = int(SR * beat * 3 * len(bars) * 2)
    x = np.zeros(n)

    def note(at, m, laut, sec=2.2):
        s = saite(m2f(m), sec) * laut
        i = int(at * SR)
        np.add.at(x, (i + np.arange(len(s))) % n, s)
    for rep in range(2):
        for b, (bass, ch) in enumerate(bars):
            at = (rep * len(bars) + b) * 3 * beat
            note(at, bass, .9)
            for q in (1, 2):
                for c in ch:
                    note(at + q * beat, c, .28, 1.0)
        for i, m in enumerate(mel):
            if m:
                note((rep * len(mel) + i) * beat, m + (12 if rep and i % 6 == 0 else 0), .8)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    f *= 1 / (1 + (fr / 3400) ** 6) * (1 - np.exp(-(fr / 170) ** 2))      # Klang eines kleinen Lautsprechers
    save(out, "radio", np.fft.irfft(f, n) + .004 * band(n, 800, 4000), .6)
    x = np.zeros(int(SR * 2.4))
    for i, m in enumerate((60, 64, 67, 72)):
        s = saite(m2f(m), 2.0)
        x[int(i * .10 * SR): int(i * .10 * SR) + len(s)] += s
    save(out, "klavier", x, .7)
    n = SR * 2
    x = np.zeros(n)
    for i in range(4):                                        # Uhr tickt zweimal je Sekunde
        d = np.arange(int(SR * .03)) / SR
        x[i * SR // 2: i * SR // 2 + len(d)] += np.exp(-d * 330) * np.sin(2 * np.pi * (2300 if i % 2 else 1900) * d)
    save(out, "ticken", x, .3)
    t = np.arange(int(SR * 3.2)) / SR
    save(out, "gong", sum(a * np.exp(-t * k) * np.sin(2 * np.pi * f * t) for f, a, k in ((392, 1, 1.4), (784, .5, 2.2), (1078, .35, 3), (1568, .2, 4))), .5)
    t = np.arange(int(SR * .9)) / SR
    x = np.zeros(len(t))
    for i in range(7):                                        # Schreibmaschine
        k = int(SR * (.02 + i * .115))
        d = np.arange(min(int(SR * .05), len(x) - k)) / SR
        x[k: k + len(d)] += np.exp(-d * 200) * band(len(d), 900, 5000) * R.uniform(.6, 1)
    save(out, "tippen", x, .45)
    n = SR * 2
    t = np.arange(n) / SR
    save(out, "motor", (.6 * np.sin(2 * np.pi * 100 * t) + .3 * np.sin(2 * np.pi * 200 * t) + .25 * band(n, 300, 1500)) * (1 + .15 * np.sin(2 * np.pi * 12 * t)), .35)


main(sys.argv[1])
