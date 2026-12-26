"""Dreiecke je Netz mal Anzahl. Aufruf: python3 tools/dreiecke.py <ordner> <bau>"""
import json
import struct
import sys

d, n = sys.argv[1:3]
b = open(f"{d}/{n}.glb", "rb").read()
g = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
j = json.load(open(f"{d}/{n}.json"))
tri = [sum(g["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"]) for m in g["meshes"]]
L = []
for k in g["nodes"]:
    if "mesh" in k:
        name = k["name"]
        a = len(j["muster"].get(name[7:], [0])) if name.startswith("muster_") else 1
        L.append((tri[k["mesh"]] * a, tri[k["mesh"]], a, name))
L.sort(reverse=True)
print("gesamt", sum(v[0] for v in L), "Menschen", len(j.get("leute", [])), "Lampen", len(j["lampen"]))
for v in L[:22]:
    print(*v)
