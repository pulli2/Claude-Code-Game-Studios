# Straßen nach Karte 4: Zwischenstand (25.12.2026, pausiert)

Karte 4 (`stadt/karte/lage.md`) ist von Chris so weit bestätigt. Das spielbare Netz ist unverändert `tools/strassennetz.py`. Der Nachfolger entsteht in `tools/strassennetz_neu.py`.

**Fertig im neuen Generator:** Verlauf aus `tools/strassenverlauf.json` (Weltmeter, dort Punkte verschieben), Berghöhen aus `tools/berghoehen.npz` (erzeugt mit `berghoehen.py`), Höhen aller Straßen (Ring 11,9 km, höchstens 7,2 %), Rampen der Ausfahrten 2 bis 5, Kreisverkehre als Ausfahrt 1 und 6, Fahrbahnflächen auf einem Plan geprüft. Gehwege und Markierungen sind geschrieben, aber noch nicht gelaufen.

**Offen, in dieser Reihenfolge**
1. Rest der Markierungen (Parkstreifen, Zebrastreifen, Pfeile) aus dem alten Generator übernehmen, Häuserzeilen an der Querstraße nur bis x 540.
2. Gelände: Welt x -700 bis 4500, z -2750 bis 3300; Ebene -0,12, Hügel im Osten ab z 2690 (am Flughafen ab z 3000) und Westen ab z -2360, Berge aus `berghoehe()`, Küste wie `kueste.gd` (`bucht()`), Wasser von Fluss und Meer -1,55 (bisher -3,55, auch `strassen_material.gd`).
3. Brücken: LB, QB, FB, NB, SB, WB, RB1, RB2, KB, Rampen über der Bahn, Steinbogen BB; Unterführungen UF und UT; Tunnel ROHR mit Portalwänden (Gelände über dem Tunnel ohne Bindung an den Einschnitt).
4. Leitplanken, Schilderbrücken je Ausfahrt mit echten Ortsnamen, gelbe Wegweiser an den Abfahrten A bis F.
5. Verkehr als geschlossene Runden mit Vorfahrt an Einmündungen und Kreisverkehren; `strassen_verkehr.gd` und `strassen.gd` haben auf `claude/project-thread-m8bejb` Änderungen (Kurventempo, Fußgänger, Nadelbäume), diese zuerst übernehmen.
6. Bilder, QA, Fahrtest, `strassennetz_neu.py` in `strassennetz.py` umbenennen.

**Abweichungen von der Karte:** Ecke des Rings bei (681, 2600) statt der Spitzkehre bei (726, 2710). Talstraße quert die A 8 bei z 1450 statt 1590, weil dort die Rampen der Ausfahrt 3 liegen. Ausfahrt 5 liegt bei z -1090 und hat nur Rampen von und nach Süden, Ausfahrt 6 folgt 400 m weiter.

**Vorgaben an die Bahn:** Die Bergbahn muss unter A 8 und Tunnelstraße schon im Tunnel liegen (Portal vor x 1400). Für die Linie zum Flughafen Berg ist bei z -943 eine Brücke der A 8 mit rund 6 m lichter Höhe vorgesehen. Der Ring um die Stadt kreuzt die Tunnelstraße bei (1059, 683) als Bahnbrücke.
