"""Schulglocke als Klang: Teiltöne einer Handglocke mit eigener Abklingzeit, acht Schläge."""
import math
import os
import random
import struct
import sys
import wave

R, DAUER = 44100, 5.0
r = random.Random(2)
out = [0.0] * int(R * DAUER)
for k in range(8):
    t0, stark = .02 + k * .27 + r.uniform(-.012, .012), .8 + .2 * r.random()
    for f, a, tau in ((1046, .5, .9), (2093, .35, .6), (2489, .30, .5), (3136, .25, .35), (4310, .18, .22), (5587, .10, .12)):
        i0 = int(t0 * R)
        for i in range(i0, min(len(out), i0 + int(tau * 5 * R))):
            t = (i - i0) / R
            out[i] += stark * a * math.exp(-t / tau) * math.sin(math.tau * f * t) * min(1, t * 900)
top = max(map(abs, out))
os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True)
with wave.open(sys.argv[1], "wb") as w:
    w.setparams((1, 2, R, 0, "NONE", ""))
    w.writeframes(b"".join(struct.pack("<h", int(v / top * 28000)) for v in out))
