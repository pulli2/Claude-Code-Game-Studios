"""Versetzt je zwei Vorfeldmasten beider Flughäfen, damit die Tragflächen beim Rollen vorbeikommen.

Aufruf: python3 -I masten_versetzen.py <assets/haus> <zielordner>
Gleiche Änderung in der Quelle: masten in flugvorfeld.py und flugvorfeld_strand.py.
"""
import json
import os
import struct
import sys

DATEIEN = {
    "vorfeld": {(-108, 152): (-131, 150), (84, 152): (127, 150)},
    "vorfeld_strand": {(-98, 152): (-126, 150), (98, 152): (126, 150)},
}
NEU = {}


def glb(quelle, ziel):
    b = bytearray(open(quelle, "rb").read())
    l = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + l])
    daten = 28 + l
    n = 0
    for knoten in j["nodes"]:
        if "mesh" not in knoten:
            continue
        t = knoten.get("translation", [0, 0, 0])
        for p in j["meshes"][knoten["mesh"]]["primitives"]:
            a = j["accessors"][p["attributes"]["POSITION"]]
            v = j["bufferViews"][a["bufferView"]]
            ab = daten + v.get("byteOffset", 0) + a.get("byteOffset", 0)
            schritt = v.get("byteStride", 12)
            ecken = [struct.unpack_from("<fff", b, ab + i * schritt) for i in range(a["count"])]
            wohin = {}
            for i, e in enumerate(ecken):
                for alt, neu in NEU.items():
                    if abs(e[0] + t[0] - alt[0]) < 3 and abs(e[2] + t[2] + alt[1]) < 3 and e[1] + t[1] > -0.1:
                        wohin[i] = (neu[0] - alt[0], alt[1] - neu[1])
            if not wohin:
                continue
            ia = j["accessors"][p["indices"]]
            iv = j["bufferViews"][ia["bufferView"]]
            f, g = {5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}[ia["componentType"]]
            ix = struct.unpack_from("<%d%s" % (ia["count"], f), b, daten + iv.get("byteOffset", 0) + ia.get("byteOffset", 0))
            for k in range(0, len(ix), 3): # Dreiecke, die nur zum Teil zum Mast gehören, sind Boden: liegen lassen
                d = ix[k:k + 3]
                if len({q in wohin for q in d}) > 1:
                    for q in d:
                        wohin.pop(q, None)
            for i, (dx, dz) in wohin.items():
                e = ecken[i]
                ecken[i] = (e[0] + dx, e[1], e[2] + dz)
                struct.pack_into("<fff", b, ab + i * schritt, *ecken[i])
            a["min"] = [min(e[k] for e in ecken) for k in range(3)]
            a["max"] = [max(e[k] for e in ecken) for k in range(3)]
            n += len(wohin)
    kopf = json.dumps(j, separators=(",", ":")).encode()
    kopf += b" " * (-len(kopf) % 4)
    rest = bytes(b[20 + l:])
    aus = struct.pack("<III", 0x46546C67, 2, 20 + len(kopf) + len(rest)) + struct.pack("<II", len(kopf), 0x4E4F534A) + kopf + rest
    open(ziel, "wb").write(aus)
    return n


def plan(quelle, ziel):
    d = json.load(open(quelle))
    d["masten"] = [list(NEU.get(tuple(m), m)) for m in d["masten"]]
    for k in d["kasten"]:
        for alt, neu in NEU.items():
            if abs((k[0] + k[3]) / 2 - alt[0]) < 0.6 and abs((k[1] + k[4]) / 2 - alt[1]) < 0.6:
                for i in (0, 3):
                    k[i] += neu[0] - alt[0]
                for i in (1, 4):
                    k[i] += neu[1] - alt[1]
    json.dump(d, open(ziel, "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    q, z = sys.argv[1:3]
    for name, NEU in DATEIEN.items():
        if [list(m) for m in NEU.values()][0] in json.load(open(os.path.join(q, name + ".json")))["masten"]:
            print(name, "ist schon versetzt")
            continue
        print(name, "Ecken versetzt:", glb(os.path.join(q, name + ".glb"), os.path.join(z, name + ".glb")))
        plan(os.path.join(q, name + ".json"), os.path.join(z, name + ".json"))
