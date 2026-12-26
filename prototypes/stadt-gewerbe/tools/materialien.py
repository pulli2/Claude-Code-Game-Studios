"""Prüft, ob jedes Material eines gebauten Modells in den Tabellen von Godot steht. Aufruf: python3 tools/materialien.py <modell.glb> ..."""
import glob
import json
import os
import re
import struct
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
T = set(re.findall(r'^\t"([\w:]+)": ', "".join(open(f).read() for f in glob.glob(P + "/stadt-*/src/*material*.gd")), re.M))
for f in sys.argv[1:]:
    b = open(f, "rb").read()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    print(os.path.basename(f), "fehlt:", sorted(m["name"] for m in j.get("materials", []) if m["name"] not in T and not re.match(r"mon_|tafel_|plakat_|foto_wache", m["name"])))
