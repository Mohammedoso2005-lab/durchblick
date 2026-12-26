// Verbindet einen Fall mit Daten und Rekonstruktionsarbeitsplatz (Kopf und Körper gleich)
import * as CT from './ct.js'; import * as CTV from './ctv.js'; import * as KOPF from './mpr_kopf.js'; import * as F from './fall.js';
export function daten(D){ return D.kopf?{lade:k=>CT.load(k),vol:k=>CT.vol(k),fort:k=>CT.progress()[k]}:{lade:k=>CTV.lade(D,k),vol:k=>CTV.vol(D,k),fort:k=>CTV.fort(D,k)}; }
// Nur ein Fall bleibt im Speicher: Ein Volumen braucht rund 50 MB
export function freigeben(D){ CTV.frei(D&&!D.kopf?D.id:null); if(!D||!D.kopf) CT.frei(); }
export const volVon=(D,q)=>D.kopf?KOPF.volumen(q):F.volumen(D,q,CTV.vol);
export const kerne=D=>[...new Set(D.fenster.map(kernVon))];
export const kernVon=f=>f==='knochen'||f==='lunge'?'knochen':'weichteil';
export function auftrag(D,q,grad,ueb){ const w=F.wort(D),d=daten(D),pat=ueb?{name:ueb,geb:'',m:D.pat.sex==='m'}:{name:D.pat.name,geb:D.pat.geb,m:D.pat.sex==='m',anders:{name:D.doppel.name,geb:D.doppel.geb}}; const ser=D.serien(grad);
  if(D.kopf) return {...KOPF.auftrag(q,pat),serien:ser,fen:['hirn','weich','knochen','fein']};
  return {id:D.id,titel:D.unters.replace(/^CT[- ]/,''),frage:D.frage,pat,vol:volVon(D,q),laden:d.lade,fort:d.fort,kerne:[['weichteil','Weich'],['knochen','Hart']],serien:ser,fen:['weich','lunge','bauch','angio','knochen'],groesse:D.groesse,regionen:D.region,arten:D.arten,hilfe:D.hilfe,tipp:D.hilfe.ax,bereich:D.bereich,mm3:2.5}; }
