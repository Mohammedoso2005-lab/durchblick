# Fortschritt

**Stand 26.12.2026:** Das Spiel ist jetzt ein reines CT-Spiel mit acht Fällen, Levelsystem und drei Schwierigkeiten. Der Röntgenteil liegt in `archiv/roentgen/` und wird nicht geladen.

| Bereich | Inhalt | Stand |
|---|---|---|
| Fälle | Thorax, Schädel, Lendenwirbelsäule, Thorax mit KM, Nieren, Leber, CT-Angiografie, Pankreas | alle spielbar |
| Schwierigkeit | Geführt, Selbstständig, Prüfung | je Fall |
| Karriere | 13 Level, 6 Ränge, Sterne, Freischalten | fertig |
| Kontrastmittel | Fragen, Laborwerte, Zugang, Paravasat, Menge, Fluss, Zeitpunkt | fertig |
| Rekonstruktion | Pflicht in jedem Fall, dazu freie Übungen | fertig |

## Offene Probleme

- Nicht auf echtem iPhone oder iPad getestet.
- Akute Hirnblutung, Schlaganfall und Polytrauma fehlen. Dafür haben wir keine frei lizenzierten Daten gefunden, die von hier erreichbar sind.
- Allergische Reaktion während der Untersuchung ist nicht spielbar. Das Risiko wird vorher erfragt und geklärt.
- Die Bilder zeigen immer die richtige Kontrastmittelphase, auch wenn du die falsche wählst. Das Spiel sagt das in der Auswertung.
- Diagnostische Referenzwerte stammen aus Sekundärquellen (`docs/CT_SOLLWERTE.md`).
- Lage der Pneumonie-Herde, OM-Linie, harter Gaumen und Bogengangsebene haben wir selbst am Bild bestimmt. Keine Fachperson hat sie geprüft.
- Anatomische Namen (Deutsch und Latein) gibt es erst beim Schädel.
- Körperdaten sind auf rund 1 bis 1,3 mm verkleinert, der harte Kernel ist berechnet. Beides ist gröber als am echten Gerät.
- Dem Schädel fehlt das Gesicht (Anonymisierung). Das Spiel sagt das dazu.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `js/main.js` | Start, Menü, Fallübersicht, Eingabe, Bildschleife |
| `js/spiel.js` | Ablauf, Gespräche, Figuren, Kamera, Auswertung |
| `js/faelle.js` | Alle Fälle als Daten: Person, Anforderung, Protokoll, Serien, Befund |
| `js/fall.js` | Regeln: Dosis, Bildfehler, Führung, Punkte |
| `js/karriere.js` | Erfahrung, Level, Rang, Freischalten |
| `js/konsole.js`, `pult.js`, `injektor.js` | RIS, Aufnahmekonsole, Pult, Injektor |
| `js/viewer2.js` | Bildbetrachter und Topogramm |
| `js/ct.js`, `ctv.js`, `ctworker.js` | CT-Volumen laden: Schädel, Körper |
| `js/mpr_*.js` | Rekonstruktion: Rechnung, Bewertung, Arbeitsplatz, Übungen |
| `js/world.js`, `chars.js`, `schilder.js` | Räume, Figuren, Schilder und Monitore |
| `tools/` | Räume (Blender), Lichtkarten, Figuren, CT-Daten erzeugen |
| `tools/test/` | Testspieler und Prüfungen |

Koordinaten: x Ost, y oben, z Süd. Flur z 0 bis 3, CT-Raum x −1 bis 6 und z −7 bis 0, Schaltraum x 6 bis 9,6. Isozentrum (2,4 / 1,0 / −4,95).

## Räume neu bauen

```
python tools/world.py AUS 96 2048            # Licht berechnen, je Raum etwa 7 min (nur einer: zone=flur)
python tools/world.py AUS 1 2048 nobake export   # nur mit unverändertem world.py seit dem Backen!
python tools/lightmaps.py AUS assets/world
node tools/pack.mjs AUS/welt.glb assets/world/welt.glb
cp AUS/welt.json assets/world/
```

Wichtig: Nach jeder Änderung an der Geometrie eines Raums muss sein Licht neu berechnet werden. Sonst passen Lichtkarte und Flächen nicht zusammen, und an den Wänden erscheinen Dreiecke.

## Tests

```
python3 -m http.server 8123 --bind 127.0.0.1
SHOTS=ordner node tools/test/blind.cjs '{"id":"niere"}'          # tippt nur auf blinkende Knöpfe
SHOTS=ordner node tools/test/lauf.cjs '{"id":"leber","grad":2,"shots":1}'   # Testspieler, auch mit Fehlern
node tools/test/menue.cjs       # ebenso falsch (Teil 1 oder 2), raum, touch
node tools/test/koerper_wert.mjs  # ebenso mpr_mess, mpr_wert
```

Fälle: lunge, kopf, lws, pneumonie, niere, leber, gefaesse, pankreas. `"wk":1` startet WebKit. Vor jedem Commit `tools/test/syntax.sh`.
