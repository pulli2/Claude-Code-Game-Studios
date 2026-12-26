"""Starre Ausrüstung für tools/wintergaeste.py: python3 blender/ski/leute.py assets/ski/ausruestung.glb
Ursprünge: Ski und Schuh an der Bindungsmitte, Stock am Griff, Helm in Augenhöhe, Bommel in seiner Mitte."""
import sys
import geraet
from kit import *

for n, q, o in (("ski", geraet.ski(1.66), (0, 0, 0)), ("schuh", geraet.schuh("farbe_schwarz", "farbe_schwarz"), (0, 0, 0)), ("stock", geraet.stock(1.15), (0, 0, -1.07)), ("helm", geraet.helm("lack", True), (0, 0, 0))):
    Modell(n).kopie(q, Matrix.Translation(o))
b = Modell("bommel")
b.drehen([(.0, -.036)] + [(.037 * math.sin(a) * (1 + .06 * (-1) ** k), -.036 * math.cos(a)) for k, a in enumerate([math.pi * i / 10 for i in range(1, 10)])] + [(.0, .036)], (0, 0, 0), "polster", 14)
aus(sys.argv[1])
