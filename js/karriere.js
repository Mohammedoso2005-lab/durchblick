// Karriere: Erfahrungspunkte, Level, Rang, Sterne. Reine Rechnung plus Speichern im Gerät.
import {FAELLE} from './faelle.js';
const KEY='durchblick.karriere.v1'; export const STUFEN=[0,65,130,195,260,325,390,455,700,1100,1700,2400,3200];
const RANG=[[1,'Azubi, 1. Jahr'],[3,'Azubi, 2. Jahr'],[5,'Azubi, 3. Jahr'],[7,'MTR'],[9,'Erfahrene Fachkraft MTR'],[11,'Leitende Fachkraft MTR']];
export const lies=()=>{ try{ const k=JSON.parse(localStorage.getItem(KEY)); if(k&&k.best) return k; }catch(e){} return {best:{}}; };
const schreib=k=>{ try{ localStorage.setItem(KEY,JSON.stringify(k)); }catch(e){} };
export const ep=k=>Object.values(k.best).reduce((a,b)=>a+[1,2,3].reduce((s,g)=>s+(b[g]||0)*g,0),0);
export const level=p=>STUFEN.reduce((l,s,i)=>p>=s?i+1:l,1);
export const rang=l=>RANG.reduce((r,[a,t])=>l>=a?t:r,'');
export const sterne=(k,id)=>[1,2,3].filter(g=>k.best[id]&&k.best[id][g]>=70).length;
export const noetig=i=>i+1; // Fall Nummer i (ab 0) öffnet mit Level i+1
export const fallOffen=(k,i)=>level(ep(k))>=noetig(i);
export const gradOffen=(k,id,g)=>g===1||!!(k.best[id]&&k.best[id][g-1]>=70);
export function stand(k=lies()){ const p=ep(k),l=level(p),v=STUFEN[l-1],n=STUFEN[l]; return {p,l,rang:rang(l),von:v,bis:n??p,teil:n?(p-v)/(n-v):1,rest:n?n-p:0}; }
// Ergebnis eintragen: Nur bestandene Fälle zählen, je Grad der beste Wert
export function eintragen(id,g,sum,ok){ const k=lies(),vor=stand(k),fv=FAELLE.map((d,i)=>fallOffen(k,i)); if(ok){ const b=k.best[id]=k.best[id]||{}; b[g]=Math.max(b[g]||0,sum); schreib(k); } const nach=stand(k); return {vor,nach,plus:nach.p-vor.p,neu:FAELLE.filter((d,i)=>!fv[i]&&fallOffen(k,i)),grad:ok&&g<3?g+1:0}; }
// Was als Nächstes dran ist: erster offener Fall ohne Stern, sonst der nächste Stern
export function naechster(k=lies()){ for(let i=0;i<FAELLE.length;i++) if(fallOffen(k,i)&&!sterne(k,FAELLE[i].id)) return {d:FAELLE[i],g:1}; for(const g of [2,3]) for(const d of FAELLE) if(sterne(k,d.id)===g-1) return {d,g}; return {d:FAELLE[0],g:3}; }
export const loeschen=()=>{ try{ localStorage.removeItem(KEY); }catch(e){} };
