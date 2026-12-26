# DURCHBLICK

3D-Simulator für das CT. Du arbeitest als MTR: Anforderung prüfen, Person abholen, lagern, Topogramm und Aufnahme fahren, alle Bilder selbst rekonstruieren, die Auffälligkeit finden und melden.
Die CT-Bilder sind echte, anonyme Patientendaten. Es ist keine Anatomie gezeichnet. Namen und Geschichten der Personen sind erfunden.

## Acht Fälle, je drei Schwierigkeiten

| Level | Untersuchung | Anlass |
|---|---|---|
| 1 | CT Thorax nativ | Schatten auf der Lunge |
| 2 | CT Schädel nativ | Sturz mit Blutverdünner |
| 3 | CT Lendenwirbelsäule | Rückenschmerz nach Krebs |
| 4 | CT Thorax mit Kontrastmittel | Fieber und Atemnot |
| 5 | CT Nieren | Blut im Urin |
| 6 | CT Oberbauch | Kontrolle nach Darmkrebs |
| 7 | CT-Angiografie Bauch und Becken | Beinschmerz beim Gehen |
| 8 | CT Oberbauch, Pankreas | Gelbsucht und Gewichtsverlust |

**Geführt** zeigt jeden Schritt an, auch ohne Vorwissen. **Selbstständig** nennt nur die Aufträge, dafür kommen Auffälligkeiten dazu. **Prüfung** läuft ohne Hilfe. Für jeden Fall gibt es Erfahrung, damit steigst du vom Azubi zur leitenden Fachkraft auf.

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
| Von selbst hinlaufen (geführt) | „Hinlaufen“ | – |
| Pause | Knopf oben rechts | Esc |

## Hinweise

Das Spiel dient zum Lernen und ist kein Medizinprodukt. Die Bilder sind nicht für Diagnosen geeignet.
Quellen und Lizenzen: [LIZENZEN.md](LIZENZEN.md). Prüfungen: [PRUEFLISTE.md](PRUEFLISTE.md).
