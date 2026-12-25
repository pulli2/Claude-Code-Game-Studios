# Flughafen Strand: Stand 25.12.2026, Arbeit pausiert

## Fertig
- `src/flughafen.gd` und die Shader sind versetzbar und drehbar (`_plan()`, `eingebettet`, `uebernimm()`, `bahn_welt()`, `stand_welt()`, `rollweg_welt()`, `abrollweg_welt()`).
- Testwege mittel, ankunft, tower, fahren, flug, knoepfe am Flughafen Berg ohne Fehler.
- Noch nicht geprüft: Bild nach dem Shaderumbau, Lauf in versetzter und gedrehter Lage, `eingebettet = true`, Testwege gross, regio, klein.

## Offen
- `blender/flughafen_strand.py` (terminal_strand), `blender/flugvorfeld_strand.py` (vorfeld_strand), `src/flughafen_strand.gd/.tscn` (`StadtFlughafenStrand extends StadtFlughafen`). Davon gibt es noch nichts.
- Schnittstelle für den Flugverkehr: `stand_anzahl()`, `stand_art(i)`, `abfertigen(p)`, `startklar(p)`, `angekommen(p)`, dazu freie Gästestände (mittel, regio) hinten in `staende`.

## Entwurf Terminal (x entlang der Fassade, y zum Vorfeld, Maße in m)
- Grundfläche x -42..42, y 0..34, ein Geschoss. Dach: 7 flache Holztonnen zu 12 m quer, Kämpfer z 5,2, Scheitel 8,6, Radius 6,99, y -9..44. Runde weiße Stützen bei x = -42 + 12k, y -8, 0, 13, 25, 34, 43.
- Palmenhof offen: x -6..6, y 13..25, Glas nach Halle und Wartebereich, Teich.
- Halle y 0..13, Türen x -24, 0, 24. Check-in: 8 Schalter x = -37 + 2i, y 9,4, Sammelband y 11,95. Automaten x ±6,2 / 7,6 / 9, y 4,5. Auskunft (12; 7,5). Autovermietung als Nische x 6..14, y 13..17. Surfladen x 20..32, y 5..12,9. Toiletten x 33..42, y 1,5..12,5.
- Trennwand y 13, 3,8 m hoch, darüber Glas. Bordkartenschleuse x -14..-10. Kontrolle x -18..-6, y 13..23,5, Spuren x -15,6 und -10,4 ab y 14,2.
- Luftseite: Wartebereich x -42..6, y 23,5..34, Café x -31..-19, y 13..22,5, Toiletten x -42..-33, y 13,2..24,2, Andenken x 6..14, y 22..34.
- Gepäckausgabe x 14..42, y 13..34, ein Band (30; 24), Ausgang x 17 in y 13, Ankunftstür x 24 in y 34.
- Gates 1 bis 3: x -24, -12, 0, Türen in y 34, danach Veranda und Fußweg aufs Vorfeld.
- Schmuck: Sonnenuntergangsstreifen an den Wänden, durchbrochene Betonsteine vor der Fassade, Korbleuchten, Name als große Buchstaben vor den mittleren Tonnen.

## Entwurf Vorfeld
- Bahn y 370, x -1100..700 (1800 m wie auf der Karte), Querwege x -1060, -150, 660, Zubringer x 84 und -84, Vorfeld x -100..100, y 44..150.
- Stände: eigene mittel x -34, regio 0, klein 24, dahinter Gäste mittel 58 und regio -72.
- Tower (64; 20), 24 m, weiß mit Streifen und umlaufendem Balkon. Feuerwache x 108..129, y 60..78. Kein Hangar.
