# DURCHBLICK

3D-Simulator für MTR. Du läufst als MTR durch die Radiologie, holst deine Patientin ab, lagerst sie und fährst am CT eine echte Untersuchung.
Die CT-Bilder sind echte, anonyme Patientendaten. Es ist keine Anatomie gezeichnet.

**Stand:** Stufe A (Flur, Wartebereich, CT-Raum, Schaltraum, ein Fall „CT Schädel nativ“). Siehe [FORTSCHRITT.md](FORTSCHRITT.md).

## Starten

- **GitHub Pages:** Settings → Pages → „Deploy from a branch“ → Branch wählen, Ordner `/ (root)`.
- **Lokal:** `python3 -m http.server 8123` im Projektordner, dann `http://127.0.0.1:8123` öffnen. Direkt als Datei öffnen geht nicht.

Es gibt keinen Bauschritt.

## Steuerung

| | Touch | Tastatur |
|---|---|---|
| Laufen | Links ziehen | W A S D |
| Umsehen | Rechts ziehen | Maus ziehen |
| Handeln | Gelber Knopf | E oder Enter |
| Pause | Knopf oben rechts | Esc |

## Hinweise

Das Spiel dient zum Lernen und ist kein Medizinprodukt. Die Bilder sind nicht für Diagnosen geeignet.
Quellen und Lizenzen: [LIZENZEN.md](LIZENZEN.md). Prüfungen: [PRUEFLISTE.md](PRUEFLISTE.md).
