# Lizenzliste

Alle Dateien, die nicht selbst erstellt sind. Dieselbe Liste steht im Spiel unter „Bildquellen“ (`lizenzen.json`).

## Medizinische Bilder

| Datei | Quelle | Lizenz | Region | Befund |
|---|---|---|---|---|
| `assets/ct/kopf_weichteil.hu` | TCIA, CPTAC-CM, Patient C3L-06715, Serie „Head 0.5“ (Kernel FC68), bezogen über NCI Imaging Data Commons, [DOI 10.7937/k9/tcia.2018.odu24gze](https://doi.org/10.7937/k9/tcia.2018.odu24gze) | CC BY 4.0 | Schädel nativ, 70 J., weiblich | Im Datensatz kein Kopfbefund dokumentiert. Grunderkrankung: Melanom |
| `assets/ct/kopf_knochen.hu` | wie oben, Serie „Bone 0.5“ (Kernel FC81) | CC BY 4.0 | Schädel nativ, Knochenkernel | wie oben |
| `assets/ct/lunge.hu`, `lunge.json` | TCIA, LIDC-IDRI, Patient LIDC-IDRI-0655, bezogen über NCI Imaging Data Commons, [DOI 10.7937/k9/tcia.2015.lo9ql9sx](https://doi.org/10.7937/k9/tcia.2015.lo9ql9sx) | CC BY 3.0 | Thorax nativ, Alter und Geschlecht im Datensatz nicht angegeben | Lungenrundherd, in den Daten von Radiologen eingezeichnet |
| `assets/ct/lws.hu`, `lws.json` | TCIA, Spine-Mets-CT-SEG, Patient 13641, bezogen über NCI Imaging Data Commons, [DOI 10.7937/kh36-ds04](https://doi.org/10.7937/kh36-ds04) | CC BY 4.0 | Lendenwirbelsäule nativ, 57 J., weiblich | Wirbelmetastase |
| `assets/ct/pneumonie.hu`, `pneumonie.json` | TCIA, COVID-19-AR, Patient COVID-19-AR-16434363, bezogen über NCI Imaging Data Commons, [DOI 10.7937/tcia.2020.py71-5978](https://doi.org/10.7937/tcia.2020.py71-5978) | CC BY 4.0 | Thorax mit Kontrastmittel, 25 J., weiblich | COVID-19-Pneumonie. Die Lage der Herde haben wir selbst am Bild bestimmt, noch nicht fachlich geprüft |
| `assets/ct/niere.hu`, `niere.json` | TCIA, C4KC-KiTS, Patient KiTS-00059, bezogen über NCI Imaging Data Commons, [DOI 10.7937/tcia.2019.ix49e8nx](https://doi.org/10.7937/tcia.2019.ix49e8nx) | CC BY 3.0 | Abdomen, arterielle Phase, 35 J., weiblich | Nierentumor, im Datensatz eingezeichnet |
| `assets/ct/leber.hu`, `leber.json` | TCIA, Colorectal-Liver-Metastases, Patient CRLM-CT-1026, bezogen über NCI Imaging Data Commons, [DOI 10.7937/qxk2-qg03](https://doi.org/10.7937/qxk2-qg03) | CC BY 4.0 | Oberbauch, portalvenös, 51 J., männlich | Lebermetastasen, im Datensatz eingezeichnet |
| `assets/ct/gefaesse.hu`, `gefaesse.json` | TCIA, CPTAC-CM, Patient C3L-06715, bezogen über NCI Imaging Data Commons, [DOI 10.7937/k9/tcia.2018.odu24gze](https://doi.org/10.7937/k9/tcia.2018.odu24gze) | CC BY 4.0 | Bauch und Becken, arterielle Phase, 70 J., weiblich | Kein Gefäßbefund im Datensatz dokumentiert |
| `assets/ct/pankreas.hu`, `pankreas.json` | TCIA, CPTAC-PDA, Patient C3L-02112, bezogen über NCI Imaging Data Commons, [DOI 10.7937/k9/tcia.2018.sc20fo18](https://doi.org/10.7937/k9/tcia.2018.sc20fo18) | CC BY 4.0 | Oberbauch, venöse Phase, 66 J., männlich | Pankreaskarzinom (Sammlung für Pankreastumoren) |
| `assets/ct/*.webp` | Vorschaubilder, direkt aus den Volumen oben berechnet | wie das jeweilige Volumen | – | – |


Bearbeitung Körper: auf den Untersuchungsbereich zugeschnitten, umgerechnet auf gleichmäßige Bildpunkte, Werte in Stufen von 4 HE gespeichert. Das scharfe Bild (harter Kernel) berechnet das Spiel aus denselben Daten. Kontrast und Kanten des harten Kernels sind deshalb eine Näherung, kein Original des Geräteherstellers.

Bearbeitung Schädel: gerade ausgerichtet, auf 0,5 × 0,5 × 1 mm gemittelt, Liege außerhalb des Kopfes entfernt, 16-Bit-HU verlustfrei gepackt. Das Gesicht hat das Archiv zur Anonymisierung entfernt.
Das Topogramm wird aus diesen CT-Daten berechnet (DRR). Es ist keine Anatomie gezeichnet.
Rauschen, Bewegung, Schieflage und Metallstreifen rechnet das Spiel in die echten Daten ein.

## Figuren und Technik

| Datei | Quelle | Lizenz |
|---|---|---|
| `assets/char/*.glb`, `*.webp`, `anim_*.bin` | [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox): Female_Adult_01, Female_Adult_09, Male_Adult_13, Female_Adult_14, Female_Adult_15, Female_Adult_17, Male_Adult_02, Male_Adult_03, Male_Adult_14, Medical_Female_01, Medical_Female_02, Medical_Male_01, Medical_Male_04. Kleidung und Haare teilweise umgefärbt | MIT |
| `lib/three.js` | [three.js](https://threejs.org) r187 | MIT (`lib/THREE-LICENSE.txt`) |

## Eigene Arbeit

Räume, Geräte, Texturen, Lichtberechnung (`assets/world`, `assets/tex`, `tools/world.py`) und Geräusche (`js/audio.js`). Stimmen kommen aus der Sprachausgabe des Geräts.

## Archiv

`archiv/roentgen/` enthält den früheren Röntgenteil. Das Spiel lädt ihn nicht. Die Handdaten dort stammen aus dem Visible Human Project (National Library of Medicine), [DOI 10.5281/zenodo.24544425](https://doi.org/10.5281/zenodo.24544425), CC BY 4.0.
