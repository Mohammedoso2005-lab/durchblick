# Fortschritt

**Stand 26.12.2026: Stufe A fertig.** Als Nächstes: Stufe B.

| Stufe | Inhalt | Stand |
|---|---|---|
| A | Flur, CT-Raum, Schaltraum, MTR, ein Patient, CT Schädel | fertig, siehe PRUEFLISTE.md |
| B | Röntgenraum mit Hand und Thorax p.a. | offen |
| C | Weitere Röntgenaufnahmen | offen |
| D | Weitere CTs und Kontrastmittel | offen |
| E | Karriere, Notfälle, Feinschliff | offen |

## Offene Probleme

- Nicht auf echtem iPhone oder iPad getestet.
- Technikwerte noch mit der Leitlinie der Bundesärztekammer abgleichen (Host nicht erreichbar). Referenzwerte (55 mGy, 850 mGy·cm) stammen aus der BfS-Liste vom 17.11.2022, gelesen über einen Suchauszug.
- Poly Haven war gesperrt. Materialien sind deshalb selbst erstellt.
- Dem Datensatz fehlt das Gesicht (Anonymisierung). Das Spiel sagt das dazu.
- Vereinzelt feine dunkle Striche an Wandstößen.
- Pult auf dem iPhone quer ist eng, die Reihe scrollt.
- Es gibt erst eine Patientin, mit vier Varianten der Anforderung.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `js/main.js` | Start, Menü, Eingabe, Bildschleife |
| `js/spiel.js` | Ablauf, Figuren, Kamera, Interaktionen |
| `js/world.js` | Räume laden, Licht, Türen, Kollision, Wegsuche |
| `js/chars.js` | Figuren, Animation, Arme und Beine |
| `js/ct.js`, `ctworker.js` | CT-Volumen, Schichten, Artefakte, Topogramm |
| `js/viewer.js`, `konsole.js`, `pult.js` | Betrachter, Aufnahmekonsole, Pult |
| `js/fall_ct_kopf.js` | Falldaten und Bewertung |
| `tools/` | Räume (Blender), Lichtkarten, Figuren, CT-Daten erzeugen |
| `tools/test/` | Testspieler und Prüfungen |

Koordinaten: x Ost, y oben, z Süd. Flur z 0 bis 3, CT-Raum x −1 bis 6 und z −7 bis 0, Schaltraum x 6 bis 9,6. Isozentrum (2,4 / 1,0 / −4,95).

## Räume neu bauen

```
python tools/world.py AUS 96 2048            # Licht berechnen, je Raum etwa 7 min (nur einer: zone=flur)
python tools/world.py AUS 1 2048 nobake export
python tools/lightmaps.py AUS assets/world
node tools/pack.mjs AUS/welt.glb assets/world/welt.glb
cp AUS/welt.json assets/world/
```

## Tests

```
python3 -m http.server 8123 --bind 127.0.0.1
SHOTS=ordner node tools/test/lauf.cjs '{"name":"a","shots":1,"fall":3,"tempo":4,"vp":{"width":390,"height":844},"touch":1}'
node tools/test/menue.cjs    # ebenso raum, falsch, touch, bilder, lauf_webkit
```

Fall: 0 Indikation fehlt, 1 Fragestellung fehlt, 2 falsches Geburtsdatum, 3 vollständig. `?test=1&tempo=4&fall=3` in der Adresse beschleunigt das Spiel.
