# Prüfliste Stufe A

Geprüft am 26.12.2026. Alles in dieser Liste wurde wirklich ausgeführt. Was nicht geprüft werden konnte, steht unten.

**Umgebung:** Chromium (Playwright, mit Touch) und WebKitGTK 2.52.6 über WebKitWebDriver, beide mit Software-Grafik. Playwright-WebKit ließ sich nicht installieren (Host gesperrt).
Die Durchgänge liefen mit vierfacher Spielzeit, einer in Echtzeit. Ein Testspieler läuft und tippt wie ein Mensch.

## Komplette Durchgänge

| Lauf | Browser, Größe | Fall | Ergebnis |
|---|---|---|---|
| Richtig | Chromium 390 × 844 (iPhone hoch) | falsches Geburtsdatum | 100, bestanden |
| Richtig | Chromium 844 × 390 (iPhone quer) | Fragestellung fehlt | 100, bestanden |
| Richtig | Chromium 820 × 1180 (iPad hoch), Mann | Indikation fehlt | 100, bestanden |
| Richtig | Chromium 1180 × 820 (iPad quer), Prüfungsmodus | vollständig | 100, bestanden |
| Richtig | Chromium 844 × 390, Echtzeit, 2:25 min | vollständig | 100, bestanden |
| Richtig | WebKit 447 × 760 (schmaler ging das Fenster nicht) | vollständig | 100, bestanden |
| Richtig | WebKit 844 × 390, Mann | Fragestellung fehlt | 100, bestanden |
| Richtig | WebKit 820 × 1140 | falsches Geburtsdatum | 100, bestanden |
| Richtig | WebKit 1180 × 760, Mann | Indikation fehlt | 100, bestanden |
| 7 Fehler | Keine Klärung, keine Hände, Ja/Nein-Frage, Metall, nicht erklärt, nicht gestützt, Seite nicht erfragt | Indikation fehlt | 66, nicht bestanden |
| 12 Fehler | Geburtsdatum übersehen, Kopf schief, ohne Band, Knierolle und Durchsage, 410 mAs, keine Knochenserie, Fenster nicht geprüft, „eilt nicht“, Diagnose gesagt, nicht gewischt, keine Hände | falsches Geburtsdatum | 36, nicht bestanden |
| 5 Fehler | Unnötige Rückfrage, Tür offen, Abbruch, Bereich und mAs zu klein, Wiederholung | vollständig | 92, bestanden |
| 3 Fehler | Kein Abgleich, Bereich abgeschnitten, nicht gemeldet | falsches Geburtsdatum | 81, nicht bestanden (Identität) |

## Funktionen

| Bereich | Geprüft | Ergebnis |
|---|---|---|
| Menü | Lern- und Prüfungsmodus, Hilfe, Einstellungen, Lizenzen, Figurwahl, Löschen | ok |
| Speichern | Neuladen mitten im Fall, an der Konsole, kaputter Spielstand, Neustart, Abbruch ins Menü | ok |
| Pause | Zeit steht, Einstellungen und zurück, Esc | ok |
| Touch | Laufen, gleichzeitig laufen und drehen, Loslassen, Seitwärts | ok |
| Räume | Flur, Wartebereich, CT-Raum, Schaltraum, alle Türen und Spender | ok |
| Kollision | 15 s Zufallslauf, 579 Messpunkte: nie in Wand oder Möbel, nie außerhalb | ok |
| Pult | Tisch in 4 Richtungen, Kopf in 6 Richtungen, Laser, Nullen, Band, Knierolle, 3 Ansichten | ok |
| Sperren | Tisch zu hoch, Nullen ohne Laser, Nullen neben dem Kopf, Kopf mit Band drehen, leerer Tisch | ok |
| Konsole | Falsche Person, Lagerung, Protokoll, unnötige Wiederholung, falsches Ziel im PACS | ok |
| Betrachter | 17 Knöpfe, axial, koronar, sagittal, Messen, Namen Deutsch und Latein | ok |
| Konsolenmeldungen | alle Läufe | 0 Fehler. 1 Warnung, die nur die Software-Grafik auslöst |
| Ladezeit | lokal bis zum Menü | ca. 6 s, 16 MB. CT-Daten (11 + 15 MB) laden danach |

## Medizinische Bilder

Gesehen und als vorhanden beurteilt: Hirnfurchen, Seitenventrikel, dritter und vierter Ventrikel, Basalganglien, Kleinhirn, Felsenbein, Mastoidzellen, Diploe. Rechts und links stimmen (radiologische Ansicht).
Fehlbilder gesehen: Rauschen, Bewegung (Doppelkontur), Metallstreifen, Schieflage, abgeschnittener Bereich.
Eine Prüfung durch eine Fachperson steht aus.

## Behobene Schwächen

1. Seite fror bei der Wegsuche bis zu 60 s ein.
2. Topogramm war schwarz, wenn die Nullposition falsch war.
3. Offene CT-Tür schob sich durch den Desinfektionsspender.
4. Beine gingen beim Hinlegen durch den Tisch.
5. MTR griff beim Stützen ins Leere.
6. Metall- und Bewegungsartefakte waren kaum sichtbar.
7. Fehlender Identitätsabgleich galt trotzdem als bestanden.
8. Unnötige Rückfrage gab keinen Punktabzug.
9. Bewegungsdaten wurden dreifach geladen (30 statt 16 MB).
10. Hinweise verdeckten den Auftragstext. Schieberegler im Betrachter war in WebKit fast unsichtbar.

## Nicht geprüft

- Echtes iPhone oder iPad: Bildrate, Safe Area, Ton, Stimmen, Speicherverbrauch.
- Klang: Die Töne laufen ohne Fehler, angehört hat sie niemand.
- Bildrate auf echter Grafikhardware. In Software liefen verkleinerte Bilder flüssig, volle Auflösung nicht.
