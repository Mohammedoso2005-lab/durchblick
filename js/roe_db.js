// Anatomie-Datenbank Hand. Die Position im Bild wird nicht von Hand eingetragen, sondern bei jeder Aufnahme aus den Knochen des CT-Datensatzes berechnet (lagen() in roe_station.js).
const FI=['Daumen','Zeigefinger','Mittelfinger','Ringfinger','Kleinfinger'],RO=['I','II','III','IV','V'],LD=['pollicis','indicis','medii','anularis','minimi'];
export const QUELLEN=[['DocCheck Flexikon: Handwurzelknochen','https://flexikon.doccheck.com/de/Handwurzelknochen'],['Kenhub: Handwurzelknochen','https://www.kenhub.com/de/library/anatomie/handwurzelknochen'],['Kenhub: Mittelhandknochen','https://www.kenhub.com/de/library/anatomie/mittelhandknochen']];
const W=(de,la,reihe,text,gel)=>({de,la,gr:'Handwurzel',reihe,text,gel});
export const KNOCHEN={
 radius:{de:'Speiche',la:'Radius',gr:'Unterarm',text:'Liegt auf der Daumenseite. Trägt den größten Teil des Handgelenks.',gel:['Elle','Kahnbein','Mondbein']},
 ulna:{de:'Elle',la:'Ulna',gr:'Unterarm',text:'Liegt auf der Kleinfingerseite. Am Ende sitzt der Griffelfortsatz.',gel:['Speiche']},
 scaphoid:W('Kahnbein','Os scaphoideum','körpernah','Bricht von den Handwurzelknochen am häufigsten. Liegt an der Speiche unter dem Daumen.',['Speiche','Mondbein','großes Vieleckbein','kleines Vieleckbein','Kopfbein']),
 lunatum:W('Mondbein','Os lunatum','körpernah','Liegt mittig an der Speiche, zwischen Kahnbein und Dreiecksbein.',['Speiche','Kahnbein','Dreiecksbein','Kopfbein','Hakenbein']),
 triquetrum:W('Dreiecksbein','Os triquetrum','körpernah','Liegt auf der Kleinfingerseite. Das Erbsenbein liegt davor.',['Mondbein','Hakenbein','Erbsenbein']),
 pisiforme:W('Erbsenbein','Os pisiforme','körpernah','Kleines, rundes Sesambein. Überlagert im Bild von oben das Dreiecksbein, das ist normal.',['Dreiecksbein']),
 trapezium:W('Großes Vieleckbein','Os trapezium','körperfern','Trägt den Daumen. Hier sitzt das Daumensattelgelenk.',['Kahnbein','kleines Vieleckbein','Mittelhandknochen I und II']),
 trapezoideum:W('Kleines Vieleckbein','Os trapezoideum','körperfern','Liegt zwischen großem Vieleckbein und Kopfbein, unter dem Zeigefingerstrahl.',['Kahnbein','großes Vieleckbein','Kopfbein','Mittelhandknochen II']),
 capitatum:W('Kopfbein','Os capitatum','körperfern','Größter Handwurzelknochen, liegt in der Mitte unter dem Mittelfingerstrahl.',['Kahnbein','Mondbein','kleines Vieleckbein','Hakenbein','Mittelhandknochen III']),
 hamatum:W('Hakenbein','Os hamatum','körperfern','Trägt zur Hohlhand einen Haken. Im Bild von oben ist er als kleiner Ring zu sehen.',['Mondbein','Dreiecksbein','Kopfbein','Mittelhandknochen IV und V']) };
for(let i=0;i<5;i++) KNOCHEN['mc'+(i+1)]={de:`Mittelhandknochen ${RO[i]}`,la:`Os metacarpale ${RO[i]}`,gr:'Mittelhand',text:`Gehört zum ${FI[i]}. Aufbau: Basis an der Handwurzel, Schaft, Köpfchen am Grundgelenk.`,gel:[i===0?'großes Vieleckbein':'Handwurzel',`Grundglied ${FI[i]}`]};
for(let i=0;i<5;i++) for(const [k,de,la] of [['pp','Grundglied','Phalanx proximalis'],['mp','Mittelglied','Phalanx media'],['dp','Endglied','Phalanx distalis']]){ if(!i&&k==='mp') continue; KNOCHEN[k+(i+1)]={de:`${de} ${FI[i]}`,la:`${la} ${i===0?'pollicis':'digiti '+LD[i]}`,gr:'Finger',text:i===0?'Der Daumen hat nur zwei Glieder: Grundglied und Endglied.':k==='pp'?'Körpernahes Fingerglied, bildet mit dem Mittelhandknochen das Grundgelenk.':k==='mp'?'Mittleres Fingerglied zwischen Mittel- und Endgelenk.':'Letztes Fingerglied. Muss im Bild ganz zu sehen sein.',gel:[]}; }
KNOCHEN.sesam_r={de:'Sesambein am Daumen, Daumenseite',la:'Os sesamoideum radiale',gr:'Sesambeine',text:'Normale Variante in der Sehne am Daumengrundgelenk. Kein Bruch.',gel:['Mittelhandknochen I']};
KNOCHEN.sesam_u={de:'Sesambein am Daumen, Kleinfingerseite',la:'Os sesamoideum ulnare',gr:'Sesambeine',text:'Normale Variante in der Sehne am Daumengrundgelenk. Kein Bruch.',gel:['Mittelhandknochen I']};
export const HAND27=Object.keys(KNOCHEN).filter(k=>!['Unterarm','Sesambeine'].includes(KNOCHEN[k].gr));
export const GRUPPEN={Handwurzel:8,Mittelhand:5,Finger:14};
export const PROJ={dp:{t:'Hand d.-p.',lang:'Hand dorso-palmar (von oben)',roll:0,flex:0,text:'Handfläche flach auf dem Detektor, Finger gestreckt und leicht gespreizt. Zentralstrahl senkrecht auf die Mitte der Hand oder das Grundgelenk des Mittelfingers.'},
 sr:{t:'Hand schräg',lang:'Hand schräg (Zitherspieler)',roll:30,flex:14,text:'Kleinfingerseite liegt auf, Daumenseite rund 30° angehoben und mit einem Keil gestützt. Finger leicht gebeugt und aufgefächert. Zentralstrahl senkrecht.'}};
export const SOLL={kV:[50,60],fda:1050,DI:250,DImax:500,quelle:'Leitlinie der Bundesärztekammer zur Qualitätssicherung in der Röntgendiagnostik (2022), Abschnitt Hände'};
