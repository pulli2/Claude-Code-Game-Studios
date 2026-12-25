class_name Bergland
extends RefCounted
## Berge als Terrain3D-Gelände (Erweiterung in addons/terrain_3d, holen mit tools/erweiterungen_holen.sh).
## Bergland.neu() liefert den fertigen Knoten in Weltkoordinaten der Szene zentrum; er darf nicht verschoben oder gedreht werden.
## Die Gebietsdateien, Beläge und Bäume in assets/berge/terrain3d erzeugt tools/terrain3d_backen.gd.

const ORDNER := "res://assets/berge/terrain3d/"
const RASTER := 2.0
## Belag: Kachelgröße in m, Tiefe der Normalen. Das Verdrehen je Rasterfeld (detiling) bleibt aus: im 2-m-Raster sieht man die Felder als Karos.
const BELAEGE := [["wiese", 2.1, 1.0], ["nadelstreu", 2.3, 1.0], ["fels", 9.0, 1.4], ["schnee", 3.2, 0.7], ["tritt", 2.6, 1.0]]
## Baumart und Sichtweiten der vier Stufen in m; die letzte ist eine einzelne Fläche
const BAEUME := ["fichte_a", "fichte_b", "kiefer_a", "fichte_jung"]
const WEITEN := [10.0, 32.0, 85.0, 2600.0]


static func neu() -> Terrain3D:
	var t := Terrain3D.new()
	t.name = "Bergland"
	t.vertex_spacing = RASTER
	t.assets = load(ORDNER + "belaege.res")
	t.material = load(ORDNER + "stoff.res")
	t.mesh_lods = 8
	t.collision_mask = 0
	t.data_directory = ORDNER + "gebiete"
	return t


## Höhe des Geländes über dem Nullpunkt, NAN außerhalb.
static func hoehe(t: Terrain3D, x: float, z: float) -> float:
	return t.data.get_surface_height(Vector3(x, 0, z))
