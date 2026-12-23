"""Straßenbaum: macht aus der Linde mit tiefer Krone einen Hochstamm (assets/models/linden_hoch.glb).

Der Stamm wird zwischen Wurzelanlauf und Krone gestreckt und die Rinde dort entsprechend öfter gekachelt.
Aufruf: python linde.py ../assets/models/linden_green.glb ../assets/models/linden_hoch.glb
"""
import json
import struct
import sys

import numpy as np

LOW, HIGH, EXTRA = 1.2, 3.2, 4.4  # gestreckter Abschnitt und zusätzliche Länge in Modellmaßen
TILES = 3


def view(j, blob, index, width):
    a = j["accessors"][index]
    v = j["bufferViews"][a["bufferView"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return a, np.ndarray((a["count"], width), np.float32, blob, start, (v.get("byteStride", 4 * width), 4))


def main(src, dst):
    data = open(src, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + size])
    blob = bytearray(data[28 + size:])
    for mesh in j["meshes"]:
        for prim in mesh["primitives"]:
            a, p = view(j, blob, prim["attributes"]["POSITION"], 3)
            bark = "bark" in j["materials"][prim["material"]]["name"]
            z = p[:, 2].copy()
            if bark:
                centre = np.array([0.1, 0.46])
                foot = np.clip(1.0 - z / LOW, 0.0, 1.0)[:, None]
                p[:, :2] = centre + (p[:, :2] - centre) * (1.0 - 0.45 * foot)
                p[:, 2] = z + EXTRA * np.clip((z - LOW) / (HIGH - LOW), 0.0, 1.0)
                _, uv = view(j, blob, prim["attributes"]["TEXCOORD_0"], 2)
                uv[(z > LOW) & (z < HIGH), 1] *= TILES
            else:
                p[:, 2] = z + EXTRA
            a["min"], a["max"] = p.min(0).tolist(), p.max(0).tolist()
    head = json.dumps(j, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(blob)))
        f.write(struct.pack("<I4s", len(head), b"JSON") + head)
        f.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)


if __name__ == "__main__":
    main(*sys.argv[1:3])
