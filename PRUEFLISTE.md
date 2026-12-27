# Prüfliste

Stand 26.12.2026. Alles hier wurde ausgeführt, in Chromium und WebKitGTK mit Software-Grafik. **Ein echtes iPhone oder iPad war nicht dabei.**
Ältere Prüfungen vor dem Umbau stehen in `archiv/roentgen/PRUEFLISTE_ALT.md`.

## Jeder Fall geführt, ohne Vorwissen

Ein Testspieler tippt nur auf blinkende Knöpfe, „Hinlaufen“ und den gelben Knopf (`blind.cjs`). So zeigt sich, ob auch Anfänger durchkommen.

| Fall | Ergebnis | Konsolenfehler |
|---|---|---|
| CT Thorax nativ | 100, Level 2 | 0 |
| CT Schädel (390 × 844, Touch) | 100 | 0 |
| CT Lendenwirbelsäule | 100 | 0 |
| CT Thorax mit Kontrastmittel | 100 | 0 |
| CT Nieren | 100 | 0 |
| CT Leber | 100 | 0 |
| CT-Angiografie | 100 | 0 |
| CT Pankreas | 100 | 0 |

## Ganze Fälle mit gezieltem Testspieler

| Lauf | Gerät | Ergebnis | Konsolenfehler |
|---|---|---|---|
| Nieren, geführt | **WebKit**, 390 × 844 | 100 | 0 |
| Angiografie, Prüfung | Chromium, 844 × 390 quer | 100 | 0 |
| Schädel, Prüfung | Chromium, 900 × 600 | 100 | 0 |
| Leber, selbstständig | Chromium, 820 × 1180 (iPad hoch) | 100 | 0 |
| Thorax mit Kontrastmittel, selbstständig | Chromium, 1180 × 820 (iPad quer) | 100 | 0 |

## Mit absichtlichen Fehlern

Das Spiel hat jeden dieser Fehler einzeln im Feedback genannt.

| Lauf | Eingebaute Fehler | Ergebnis |
|---|---|---|
| Pankreas | Geburtsdatum übersehen, kein Abgleich, keine Hände, schief gelagert, Metall, Kontrastmittelrisiko ungeklärt, Schmerz am Zugang ignoriert, Diagnose gesagt | 68, nicht bestanden |
| Leber | Nicht erklärt, Tür offen, Arme unten, keine Knierolle, 420 mAs, Stelle dreimal verfehlt, nicht gemeldet, nicht gewischt | 67, nicht bestanden |
| Thorax mit Kontrastmittel | Indikation fehlt, Ja/Nein-Frage, Abbruch, Bereich zu kurz, 140 kV, keine Hände danach | 76, nicht bestanden |
| Lendenwirbelsäule | Nicht gestützt, nicht gemeldet, keine Ansage, unscharfes Bild freigegeben | 89, bestanden |
| Angiografie | Unnötige Rückfrage, Zugang nicht geprüft, 60 mAs | 92, bestanden |
| Thorax nativ | Rekonstruktion: Winkel, Kernel, Dicke, Bereich, Fenster, Name falsch | 93, Rekonstruktion 69 |

## Funktionen

| Bereich | Geprüft | Ergebnis |
|---|---|---|
| Menü (`menue.cjs`) | Hilfe, Einstellungen, Quellen, Figurwahl, gesperrte Fälle, Freischalten, Level, Pause, Fortsetzen, Neustart, kaputter Spielstand, Löschen | ok |
| Falsche Eingaben (`falsch.cjs`) | Pult, Person, Lagerung, Protokoll, Kontrastmittel, Ansage, Zugang, Bildkontrolle, Befund, PACS | ok |
| Laufen Bild für Bild (`gang.cjs`) | Allein, mit Patient, Arm in Arm, Kurven, „Hinlaufen“: kein Rücksprung, kein Stocken | ok |
| Aufstehen, Hinlegen, Aufhelfen (`uebergang.cjs`) | Hüfte springt nie | ok |
| Touch (`touch.cjs`) | Laufen, gleichzeitig drehen, loslassen, seitwärts | ok |
| Räume (`raum.cjs`) | 20 Ziele, alle Türen, 12 s Zufallslauf: nie in Wand oder Möbel | ok |
| Kamera (`kamera.cjs`) | 6 Stellen, 4 Richtungen, Bilder angesehen | ok nach Korrektur |
| Rechnen (`mpr_mess.mjs`) | Winkel, Maße, Seiten | 54 von 54 |
| Bewertung Schädel, NNH, Felsenbein (`mpr_wert.mjs`) | perfekt und jeder Fehler einzeln | 474 von 474 |
| Bewertung Körperfälle (`koerper_wert.mjs`) | perfekt und jeder Fehler einzeln | 792 von 792 |

## In dieser Runde gefunden und behoben

1. Wände und Schränke im CT-Raum zeigten Dreiecke. Die Lichtkarte passte bei 34 % der Fläche nicht zum Modell. Neu berechnet, jetzt praktisch 0 %.
2. Bildfläche beim Suchen war rund 85 px zu hoch und ragte unten aus dem Schirm.
3. Flussrate 3 ml/s galt am Bauch als richtig. Die CT-Leitlinie nennt 3,7 bis 6,3 ml/s.
4. Kamera steckte in Schränken und zeigte graue Flächen.
5. Pultansicht „Von oben“ zeigte den Körper kaum, „Seite“ war verdeckt.
6. CT-Bilder standen klein in leerer Luft. Sie füllen jetzt das Feld.
7. Knopf „Zeig mir die richtige Höhe“ war unlesbar.
8. Wandtafel im Schaltraum war von ihrer Rückplatte verdeckt.
9. Knochenfenster der Wirbelsäule war zu dunkel.
10. „Herr Brandt lagern“ heißt jetzt „Herrn Brandt lagern“.
11. Scan war möglich, obwohl der Tisch 23 cm zu tief stand. Die gesuchte Stelle lag dann außerhalb des Bildes. Jetzt fährt der Tisch zu tief nicht mehr in den Ring.
12. Durch diese Sperre riet die Führung am Fallende kurzzeitig zu einem gesperrten Knopf. Der blinde Lauf fand es, die Reihenfolge ist gedreht.
13. Beim Laufen lief der Körper der Spielfigur bis zu 1,5 m voraus und sprang bei jeder Schleife zurück, beim Patienten bis zu 1,3 m. Ursache: Die Bewegungsdaten enthielten den Weg noch einmal. Vom Nutzer gemeldet.
14. Der Patient blieb in Kurven und an der Tür stehen und lief der Kamera ins Bild. Er geht jetzt gleichmäßig schräg neben der Spielfigur.
15. Beim Aufstehen vom Stuhl rutschte der Patient 40 cm zurück, beim Aufstehen vom Tisch sprang er 74 cm zur Seite, beim Hinsetzen rutschte er 65 cm die Tischkante entlang.

## Nicht geprüft

- Echtes iPhone und iPad: Bildrate, Ton, Stimmen, Speicher.
- Klang hat niemand angehört.
- Keine Fachperson hat Bilder, Befundstellen und Texte geprüft.
- Dosis-Referenzwerte (DRW 2022) stammen aus Sekundärquellen. Das Originaldokument war gesperrt.
