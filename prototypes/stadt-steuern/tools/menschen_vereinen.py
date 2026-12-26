#!/usr/bin/env python3
"""Vereint die Gangtempo-Tabellen aller Pakete. Jedes Paket bringt sein eigenes menschen/menschen.json mit und überschreibt
beim Entpacken das vorige; fehlt ein Mensch darin, bleibt er in der Stadt weg.
    python3 -I menschen_vereinen.py <projektordner> <paket.zip> ..."""
import json, pathlib, sys, zipfile

ziel = pathlib.Path(sys.argv[1]) / "assets/menschen/menschen.json"
alle = {}
for z in sys.argv[2:]:
    with zipfile.ZipFile(z) as q:
        for n in q.namelist():
            if n.endswith("menschen/menschen.json"):
                for k, v in json.loads(q.read(n)).items():
                    alle.setdefault(k, {}).update(v)
if ziel.exists():
    for k, v in json.loads(ziel.read_text()).items():
        alle.setdefault(k, {}).update(v)
da = {k: v for k, v in alle.items() if (ziel.parent / f"{k}.glb").exists()}
ziel.write_text(json.dumps(da, indent=1))
print(len(da), "Menschen, ohne Modell:", sorted(set(alle) - set(da)))
