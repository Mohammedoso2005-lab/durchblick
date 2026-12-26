# Lizenzliste

Alle Dateien, die nicht selbst erstellt sind. Dieselbe Liste steht im Spiel unter „Bildquellen und Lizenzen“ (`lizenzen.json`).

## Medizinische Bilder

| Datei | Quelle | Lizenz | Region | Befund |
|---|---|---|---|---|
| `assets/ct/kopf_weichteil.hu` | TCIA, CPTAC-CM, Patient C3L-06715, Serie „Head 0.5“ (Kernel FC68), bezogen über NCI Imaging Data Commons, [DOI 10.7937/k9/tcia.2018.odu24gze](https://doi.org/10.7937/k9/tcia.2018.odu24gze) | CC BY 4.0 | Schädel nativ, 70 J., weiblich | Im Datensatz kein Kopfbefund dokumentiert. Grunderkrankung: Melanom |
| `assets/ct/kopf_knochen.hu` | wie oben, Serie „Bone 0.5“ (Kernel FC81) | CC BY 4.0 | Schädel nativ, Knochenkernel | wie oben |
| `assets/xray/hand.vol`, `hand.haut`, `hand.netz`, `hand.json` | Visible Human Project (National Library of Medicine), Whole-body CT stitched, Frau VHP-F, bezogen über NCI Imaging Data Commons (`nlm_visible_human_project`), [DOI 10.5281/zenodo.24544425](https://doi.org/10.5281/zenodo.24544425) | CC BY 4.0 | Rechte Hand mit Handgelenk, 59 J., weiblich, Körperspenderin | Kein Befund dokumentiert. Nur als Anatomiemodell verwendet |

Bearbeitung Hand: in 17 Knochengruppen zerlegt, Finger rechnerisch gestreckt, Gelenkspalte dabei neu gesetzt, linke Hand durch Spiegelung. Alle Röntgenbilder der Hand werden daraus berechnet (DRR). Die Knochennamen wurden an DocCheck Flexikon und Kenhub geprüft.

Bearbeitung Schädel: gerade ausgerichtet, auf 0,5 × 0,5 × 1 mm gemittelt, Liege außerhalb des Kopfes entfernt, 16-Bit-HU verlustfrei gepackt. Das Gesicht hat das Archiv zur Anonymisierung entfernt.
Das Topogramm wird aus diesen CT-Daten berechnet (DRR). Es ist keine Anatomie gezeichnet.
Rauschen, Bewegung, Schieflage und Metallstreifen rechnet das Spiel in die echten Daten ein.

## Figuren und Technik

| Datei | Quelle | Lizenz |
|---|---|---|
| `assets/char/*.glb`, `*.webp`, `anim_*.bin` | [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox): Female_Adult_01, Female_Adult_09, Male_Adult_13, Medical_Female_01, Medical_Female_02, Medical_Male_01, Medical_Male_04. Kleidung und Haare teilweise umgefärbt | MIT |
| `lib/three.js` | [three.js](https://threejs.org) r187 | MIT (`lib/THREE-LICENSE.txt`) |

## Eigene Arbeit

Räume, Geräte, Texturen, Lichtberechnung (`assets/world`, `assets/tex`, `tools/world.py`) und Geräusche (`js/audio.js`). Stimmen kommen aus der Sprachausgabe des Geräts.
