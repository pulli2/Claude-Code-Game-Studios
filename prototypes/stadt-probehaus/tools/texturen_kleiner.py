"""Begrenzt Texturen kleiner Gegenstände (größte Kante unter 0,7 m) auf 1K. Danach neu importieren."""
import glob, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
n = 0
for p in glob.glob("assets/models/*/*.gltf"):
    g = json.load(open(p))
    big = max(max(b - a for a, b in zip(g["accessors"][q["attributes"]["POSITION"]]["min"], g["accessors"][q["attributes"]["POSITION"]]["max"]))
              for m in g["meshes"] for q in m["primitives"])
    if big > .7:
        continue
    for i in glob.glob(os.path.dirname(p) + "/**/*.import", recursive=True):
        s = open(i).read()
        t = re.sub(r"process/size_limit=\d+", "process/size_limit=1024", s)
        if t != s:
            open(i, "w").write(t)
            n += 1
print(n, "Texturen auf 1K begrenzt")
