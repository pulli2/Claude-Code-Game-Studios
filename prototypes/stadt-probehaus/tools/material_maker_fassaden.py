"""Schreibt die Material-Maker-Graphen der Fassadenprobe: python tools/material_maker_fassaden.py <ausgabeordner>

ziegel_rot_mm.ptex: Läuferverband, 2 m Kachel, 8 Steine zu 25 cm und 27 Lagen zu 7,4 cm
kratzputz_mm.ptex:  körniger Kratzputz, 2 m Kachel
Die Dateien lassen sich in Material Maker 1.8 öffnen und dort von Hand weiter verändern. Export: docs/werkzeuge.md
"""
import json
import sys

FBM = dict(value=0, perlin=1, simplex=2, cellular=3, cellular2=4, voronoise=9)
MISCH = dict(normal=0, multiply=2, screen=3, overlay=4, soft=6, lighten=9, darken=10, add=12)


class Graph:
    def __init__(self, name):
        self.name, self.knoten, self.kanten = name, [], []

    def neu(self, art, werte, *ein, seed=None):
        """legt einen Knoten an; ein = Quellen je Eingang (Name, (Name, Ausgang) oder None)"""
        n = f"{art}_{len(self.knoten)}"
        k = dict(name=n, type=art, parameters=werte, node_position=dict(x=len(self.knoten) % 9 * 280, y=len(self.knoten) // 9 * 320))
        if seed is not None:
            k.update(seed_int=seed, seed_locked=True)
        self.knoten.append(k)
        for port, q in enumerate(ein):
            if q is not None:
                q = q if isinstance(q, tuple) else (q, 0)
                self.kanten.append({"from": q[0], "from_port": q[1], "to": n, "to_port": port})
        return n

    def fbm(self, art, skala, stufen=6, halt=0.55, seed=0, sy=None):
        return self.neu("fbm2", dict(noise=FBM[art], scale_x=skala, scale_y=sy or skala, folds=0, iterations=stufen, persistence=halt, offset=0), seed=seed)

    def verlauf(self, quelle, *punkte):
        """punkte: (Stelle, Grau) oder (Stelle, r, g, b)"""
        ps = [dict(pos=p[0], a=1, r=p[1], g=p[2] if len(p) > 2 else p[1], b=p[3] if len(p) > 2 else p[1]) for p in punkte]
        return self.neu("colorize", dict(gradient=dict(type="Gradient", interpolation=1, points=ps)), quelle)

    def misch(self, art, oben, unten, wie_viel=1.0, maske=None):
        return self.neu("blend", dict(blend_type=MISCH[art], amount=wie_viel), oben, unten, maske)

    def fertig(self, ordner, farbe, rau, normal, ao, hoehe):
        weiss = dict(type="Color", r=1, g=1, b=1, a=1)
        self.knoten.append(dict(name="Material", type="material", node_position=dict(x=2800, y=0), parameters=dict(
            albedo_color=weiss, ao=1, depth_scale=0.2, emission_energy=1, metallic=0, normal=1, roughness=1, size=11, sss=0, flags_transparent=False)))
        for port, q in ((0, farbe), (2, rau), (4, normal), (5, ao), (6, hoehe)):
            self.kanten.append({"from": q, "from_port": 0, "to": "Material", "to_port": port})
        json.dump(dict(name=self.name, label="Graph", type="graph", parameters={}, node_position=dict(x=0, y=0), nodes=self.knoten, connections=self.kanten),
                  open(f"{ordner}/{self.name}.ptex", "w"), indent=1)

    def normale(self, hoehe, kraft):
        return self.neu("normal_map", dict(param0=11, param1=kraft, param2=0, param4=1), hoehe)


def ziegel(ordner):
    g = Graph("ziegel_rot_mm")
    # Steine: Kanten zweimal verzogen, grob (ungleich gesetzt) und fein (ausgebrochen)
    stein = g.neu("bricks", dict(pattern=0, repeat=1, rows=27, columns=8, row_offset=0.5, mortar=0.08, bevel=0.07, round=0.04, corner=0.0), seed=3)
    grob, fein = g.fbm("simplex", 9, 3, 0.4, seed=11), g.fbm("simplex", 32, 7, 0.7, seed=12)
    krumm = g.neu("warp", dict(mode=0, amount=0.0045, eps=0.05), stein, grob)
    form = g.neu("warp", dict(mode=0, amount=0.0022, eps=0.01), krumm, fein)
    zufall = g.neu("warp", dict(mode=0, amount=0.0045, eps=0.05), (stein, 1), grob)
    ist_stein = g.verlauf(form, (0.10, 0), (0.42, 1))
    # Farbe: jeder Stein aus einer Palette, darin Brandflecken und Korn
    ton = g.verlauf(zufall, (0.0, 0.34, 0.22, 0.18), (0.12, 0.45, 0.25, 0.19), (0.22, 0.58, 0.29, 0.20), (0.55, 0.66, 0.34, 0.23), (0.80, 0.70, 0.40, 0.29), (1.0, 0.75, 0.48, 0.37))
    brand = g.verlauf(g.fbm("simplex", 10, 7, 0.65, seed=21), (0.30, 0.68), (0.52, 1.0), (0.75, 1.0))
    korn = g.verlauf(g.fbm("simplex", 32, 8, 0.85, seed=22), (0.25, 0.72), (0.5, 0.95), (0.75, 1.0))
    farbe = g.misch("multiply", korn, g.misch("multiply", brand, ton, 0.75), 0.9)
    staub = g.verlauf(g.fbm("simplex", 9, 9, 0.78, seed=23), (0.56, 0), (0.80, 0.6))
    farbe = g.misch("normal", g.neu("uniform", dict(color=dict(type="Color", r=0.76, g=0.62, b=0.54, a=1))), farbe, 1.0, staub)
    fuge = g.verlauf(g.fbm("simplex", 32, 10, 0.95, seed=24), (0.25, 0.52, 0.48, 0.41), (0.5, 0.67, 0.63, 0.55), (0.75, 0.76, 0.72, 0.64))
    albedo = g.misch("normal", farbe, fuge, 1.0, ist_stein)
    # Höhe: Fuge zurück, Steinkopf leicht bucklig mit Poren
    buckel = g.verlauf(g.fbm("simplex", 20, 5, 0.40, seed=31), (0.2, 0.93), (0.8, 1.0))
    poren = g.verlauf(g.fbm("cellular", 32, 4, 0.6, seed=32), (0.02, 0.75), (0.12, 1.0))
    kopf = g.misch("multiply", poren, buckel, 0.35)
    sand = g.verlauf(g.fbm("simplex", 32, 8, 0.8, seed=33), (0.2, 0.46), (0.8, 0.56))
    hoehe = g.misch("normal", kopf, sand, 1.0, g.verlauf(form, (0.02, 0), (0.75, 1)))
    ao = g.verlauf(form, (0.0, 0.55), (0.6, 1.0))
    rau = g.verlauf(g.fbm("simplex", 16, 8, 0.7, seed=34), (0.2, 0.78), (0.8, 0.95))
    g.fertig(ordner, albedo, rau, g.normale(hoehe, 0.5), ao, hoehe)


def putz(ordner):
    g = Graph("kratzputz_mm")
    korn = g.verlauf(g.fbm("cellular", 32, 4, 0.62, seed=41), (0.05, 1.0), (0.55, 0.15))
    sand = g.fbm("simplex", 32, 6, 0.7, seed=42)
    kelle = g.fbm("simplex", 5, 6, 0.6, seed=43)                  # Wellen vom Auftragen
    zug = g.fbm("simplex", 30, 5, 0.6, seed=44, sy=9)            # senkrechte Kratzer
    h = g.misch("normal", korn, sand, 0.42)
    h = g.misch("overlay", zug, h, 0.45)
    hoehe = g.misch("normal", kelle, h, 0.2)
    farbe = g.verlauf(h, (0.15, 0.52), (0.5, 0.62), (0.85, 0.68))
    wolken = g.verlauf(g.fbm("simplex", 3, 7, 0.55, seed=45), (0.25, 0.90), (0.75, 1.0))
    albedo = g.misch("multiply", wolken, farbe, 0.8)
    ao = g.verlauf(h, (0.1, 0.65), (0.5, 1.0))
    rau = g.verlauf(h, (0.2, 0.96), (0.8, 0.86))
    g.fertig(ordner, albedo, rau, g.normale(hoehe, 0.16), ao, hoehe)


if __name__ == "__main__":
    ziegel(sys.argv[1])
    putz(sys.argv[1])
