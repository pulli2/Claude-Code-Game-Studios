# Fototexturen statt erzeugter Texturen

Ordner mit dem Namen eines Materials anlegen und die Texturdateien hineinlegen. Das Spiel nimmt
sie dann statt der aus Code erzeugten Textur.

| Ordner | Material | Vorschlag (Poly Haven, CC0) |
|---|---|---|
| `asphalt/` | Fahrbahn | z. B. „asphalt_02“ |
| `walk/` | Gehwegplatten | z. B. „paving_stones“ |
| `curb/`, `concrete/` | Bordstein, Beton | z. B. „concrete_floor“ |
| `roof/` | Dächer | z. B. „roof_tiles“ oder Dachpappe |
| `wood/` | Holzkisten | z. B. „wood_planks“ |
| `sand/` | Sandsäcke | z. B. „fabric“ / „burlap“ |

Erkannt werden Poly-Haven-Namen (`…_diff_2k.jpg`, `…_nor_gl_2k.jpg`, `…_rough_2k.jpg`) und
ambientCG-Namen (`…_Color.jpg`, `…_NormalGL.jpg`, `…_Roughness.jpg`). Eine Farbtextur reicht,
Normal- und Rauheitstextur sind optional.

## Fassaden

Fassaden nehmen ein Foto aus diesen Ordnern und malen die Fenster darauf (ein Foto ≈ 1,5 m):

| Ordner | Fassade |
|---|---|
| `facade_brick/` | dunkler Ziegel (z. B. red_brick_03) |
| `facade_brick_light/` | heller Ziegel (z. B. red_brick) |
| `facade_plaster/` | Putz beige (z. B. beige_wall_001) |
| `facade_plaster_light/` | Putz hell/grau, auch bläulich getönt (z. B. grey_plaster) |
| `concrete/` | graue Fassade, Beton, Gesims (z. B. cracked_concrete_wall) |

Ohne eigenen Ordner nehmen `curb` den Gehweg, `parapet` den Beton und `roof` den Asphalt.

## Graffiti und Asphaltschäden

`decals/` enthält ausgeschnittene Teile aus ambientCG GraffitiSet001 (`graffiti_00.png` … `graffiti_15.png`,
512 px mit Alpha) und AsphaltDamageSet001 (`asphalt_damage_0.png` … `_3.png` mit `_nor_gl`-Normalen).
`src/level/street_dressing.gd` legt sie als flache, halbtransparente Flächen auf Fassaden und Fahrbahn.
Flächen statt Decal-Knoten, weil Decals im Kompatibilitäts-Renderer nicht gezeichnet werden.
