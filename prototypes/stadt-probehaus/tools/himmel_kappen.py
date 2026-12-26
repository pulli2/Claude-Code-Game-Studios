"""Begrenzt die Sonnenscheibe eines HDR-Himmels (Radiance-Datei): sonst laufen Spiegelungen über und werden weiß und schwarz.
python himmel_kappen.py <quelle.hdr> <ziel.hdr> [höchstwert]"""
import sys

import numpy as np

raw = open(sys.argv[1], "rb").read()
cap = float(sys.argv[3]) if len(sys.argv) > 3 else 1000.0
i = raw.index(b"\n\n") + 2
j = raw.index(b"\n", i)
f = raw[i:j].split()
h, w = int(f[1]), int(f[3])
d = np.frombuffer(raw, np.uint8, offset=j + 1)
px = np.empty((h, 4, w), np.uint8)
p = 0
for y in range(h):                                             # lauflängenkodierte Zeilen
    assert d[p] == 2 and d[p + 1] == 2
    p += 4
    for c in range(4):
        x = 0
        while x < w:
            n = int(d[p])
            if n > 128:
                px[y, c, x:x + n - 128] = d[p + 1]
                x += n - 128
                p += 2
            else:
                px[y, c, x:x + n] = d[p + 1:p + 1 + n]
                x += n
                p += 1 + n
e = px[:, 3].astype(int)
v = px[:, :3].astype(float) * np.where(e, 2.0 ** (e - 136), 0)[:, None]
top = v.max(1)
bad = top > cap
print("größter Wert", top.max(), "Bildpunkte über", cap, ":", int(bad.sum()), "Lichtanteil vorher", v.mean())
ys, xs = np.nonzero(bad)
new = v[ys, :, xs] * (cap / top[ys, xs])[:, None]
v[ys, :, xs] = new
print("Lichtanteil nachher", v.mean())
ex = np.floor(np.log2(cap)) + 1
px[ys, :3, xs] = np.clip(new * 2.0 ** (8 - ex), 0, 255).astype(np.uint8)
px[ys, 3, xs] = int(ex + 128)
with open(sys.argv[2], "wb") as o:
    o.write(raw[:j + 1])
    for y in range(h):
        o.write(bytes((2, 2, w >> 8, w & 255)))
        for c in range(4):
            r = px[y, c].tobytes()
            for x in range(0, w, 128):
                q = r[x:x + 128]
                o.write(bytes((len(q),)) + q)
