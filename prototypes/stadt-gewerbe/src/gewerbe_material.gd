class_name GewerbeMaterial
extends RefCounted
## Materialien für Bank, Supermarkt, Tankstelle und Ladepark. Schreibweise wie WacheMaterial.T, das diese Tabelle von selbst mitliest.
## `atlas` = Bildtafel aus assets/bilder/gewerbe (tools/etiketten.py).

const T := {
	"ware": {"atlas": "ware", "rough": 0.38},
	"ware_folie": {"atlas": "ware", "rough": 0.22, "glanz": 0.6},
	"schild": {"atlas": "schild", "rough": 0.45},
	"schild_licht": {"atlas": "schild", "licht": 0.95, "rough": 0.2},
	# Bank
	"fassade_bank": {"wand": Color(0.46, 0.385, 0.28), "foto": "scan_quader_hell", "bump": "sandstone_blocks_08", "platte": Vector2(1.1, 0.55), "versatz": 0.5, "tile": 2.6, "tiefe": 0.65, "rau": 0.78, "schmutz": 0.7, "wetter": 0.8, "streuung": 0.09, "fuge": 0.012, "fase": 0.028, "fugenton": 0.45},
	"fassade_bank_glatt": {"wand": Color(0.52, 0.44, 0.325), "foto": "scan_marmor", "bump": "sandstone_blocks_08", "platte": Vector2(1.4, 0.7), "versatz": 0.5, "tile": 2.6, "tiefe": 0.4, "rau": 0.74, "schmutz": 0.6, "wetter": 0.75, "streuung": 0.06, "fuge": 0.003, "fase": 0.006, "fugenton": 0.6},
	"wand_marmor_bank": {"wand": Color(0.66, 0.565, 0.42), "foto": "scan_marmor", "bump": "eigen_lack", "platte": Vector2(1.0, 1.55), "tile": 2.2, "tiefe": 0.3, "rau": 0.24, "schmutz": 0.35, "streuung": 0.09, "fuge": 0.0022, "fase": 0.005, "fugenton": 0.6, "zeichnung": 1.5},
	"wand_bank": {"wand": Color(0.68, 0.64, 0.54), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.6, "tile": 2.2, "tiefe": 0.5, "rau": 0.66},
	"wand_bank_blau": {"wand": Color(0.045, 0.085, 0.15), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.5, "tile": 2.2, "tiefe": 0.5, "rau": 0.6},
	"wand_beton_bank": {"wand": Color(0.42, 0.425, 0.42), "foto": "scan_beton", "bump": "concrete_wall_008", "platte": Vector2(1.6, 1.0), "tile": 2.0, "tiefe": 0.7, "rau": 0.7, "schmutz": 0.7, "streuung": 0.08, "fuge": 0.004, "fase": 0.008},
	"boden_bank": {"wand": Color(0.66, 0.60, 0.49), "farbe2": Color(0.045, 0.062, 0.10), "farbe3": Color(0, 0, 0), "muster": 5, "platte": Vector2(0.9, 0.9), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.7, "tiefe": 0.25, "rau": 0.17, "schmutz": 0.7, "streuung": 0.07, "fuge": 0.0014, "fase": 0.003, "fugenton": 0.6, "zeichnung": 1.4},
	"boden_bank_foyer": {"wand": Color(0.62, 0.565, 0.47), "farbe2": Color(0.10, 0.115, 0.15), "farbe3": Color(0, 0, 0), "muster": 1, "platte": Vector2(0.45, 0.45), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.7, "tiefe": 0.25, "rau": 0.20, "schmutz": 0.9, "streuung": 0.06, "fuge": 0.0014, "fase": 0.003, "fugenton": 0.6},
	"boden_tresor": {"wand": Color(0.33, 0.34, 0.35), "farbe2": Color(0.24, 0.25, 0.26), "farbe3": Color(0, 0, 0), "muster": 1, "platte": Vector2(0.6, 0.6), "foto": "granite_tile", "bump": "eigen_lack", "tile": 1.7, "tiefe": 0.3, "rau": 0.26, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.003, "fugenton": 0.5},
	"fries_marmor_nacht": {"wand": Color(0.030, 0.040, 0.062), "platte": Vector2(0.6, 0.6), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.6, "tiefe": 0.2, "rau": 0.14, "schmutz": 0.6, "streuung": 0.05, "fuge": 0.001, "fase": 0.002, "fugenton": 0.5},
	"teppich_bank": {"wand": Color(0.035, 0.060, 0.105), "farbe2": Color(0.05, 0.085, 0.14), "farbe3": Color(0.36, 0.26, 0.10), "muster": 2, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.6, "streuung": 0.05, "fuge": 0.001, "fase": 0.002, "fugenton": 0.8},
	"stern_blau": {"color": Color(0.05, 0.095, 0.20), "rough": 0.14, "bump": "eigen_lack", "tile": 1.6, "bumpy": 0.1},
	"leder_nacht": {"color": Color(0.022, 0.040, 0.075), "rough": 0.40, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.7},
	"leder_cognac": {"color": Color(0.26, 0.105, 0.035), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.7},
	"tresorstahl": {"color": Color(0.56, 0.57, 0.58), "metal": 1.0, "rough": 0.30, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.05},
	"tresorstahl_dunkel": {"color": Color(0.22, 0.23, 0.245), "metal": 1.0, "rough": 0.36, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.06},
	"goldbarren": {"color": Color(1.0, 0.66, 0.20), "metal": 1.0, "rough": 0.22, "bump": "painted_plaster_wall", "tile": 0.25, "bumpy": 0.18},
	"kassettenlicht": {"glow": Color(1.0, 0.955, 0.86), "energy": 1.25},
}
