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
