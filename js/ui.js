// Oberfläche: Hinweise, Gespräche, Vollbild-Computer
import * as A from './audio.js';
export const $=s=>document.querySelector(s); export const el=(t,c,h)=>{ const e=document.createElement(t); if(c)e.className=c; if(h!=null)e.innerHTML=h; return e; };
export const btn=(t,fn,c='')=>{ const b=el('button','kn '+c,t); b.onclick=e=>{ A.sfx.klick(); fn(e); }; return b; };
let tt; export function toast(t,art=''){ const e=$('#toast'); e.textContent=t; const z=$('#ziel'),u=z&&z.getBoundingClientRect().bottom||0; e.style.top=u>74&&$('#comp').hidden?u+8+'px':''; e.className='an '+art; clearTimeout(tt); tt=setTimeout(()=>e.className='',2600+t.length*25); }
export function ziel(t){ const e=$('#ziel'); e.textContent=t||''; e.hidden=!t; }
export const offen=()=>!$('#dialog').hidden||!$('#comp').hidden||!$('#voll').hidden||!$('#pult').hidden;
let dn=0;
// wer: Name, text, wahl: [{t,v,c}] -> Promise(v)
export function dialog(wer,text,wahl,{fig,sex='f',stumm}={}){ const d=$('#dialog'); const id=++dn; d.hidden=false; d.innerHTML=''; d.append(el('div','d-wer',wer),el('p','d-text',text)); if(fig) fig.speak=Math.min(6,.8+text.length*.055); if(!stumm) A.say(text,{sex}); const w=el('div','d-wahl'); d.append(w);
  return new Promise(r=>{ for(const o of (wahl||[{t:'Weiter',v:0}])){ const b=btn(o.t,()=>{ if(id!==dn) return; d.hidden=true; if(fig) fig.speak=0; A.hush(); r(o.v); },o.c||''); if(o.id) b.id=o.id; w.append(b); } }); }
export function dialogZu(){ dn++; $('#dialog').hidden=true; }
export function comp(titel,{schliessbar=true,onZu}={}){ const c=$('#comp'); $('#toast').className=''; c.hidden=false; c.innerHTML=''; c.classList.remove('schmal'); const k=el('header','c-kopf'); k.append(el('strong','',titel)); const sp=el('span','c-zusatz'); k.append(sp); if(schliessbar){ const b=btn('Bildschirm verlassen',()=>{ compZu(); onZu&&onZu(); },'leise'); b.id='comp-zu'; k.append(b); } const m=el('main','c-main'); c.append(k,m); return {m,sp,c}; }
export function compZu(){ $('#comp').hidden=true; $('#comp').innerHTML=''; }
export function voll(inhalt,cls=''){ $('#toast').className=''; const v=$('#voll'); v.className=cls; v.hidden=false; v.innerHTML=''; v.append(inhalt); v.scrollTop=0; return v; }
export function vollZu(){ $('#voll').hidden=true; $('#voll').innerHTML=''; }
export function halten(b,fn){ let t; const los=e=>{ e.preventDefault(); if(t) return; fn(1); t=setInterval(()=>fn(1),90); b.classList.add('druck'); }, aus=()=>{ clearInterval(t); t=0; b.classList.remove('druck'); fn(0); }; b.addEventListener('pointerdown',los); for(const n of ['pointerup','pointerleave','pointercancel']) b.addEventListener(n,()=>t&&aus()); b.addEventListener('keydown',e=>{ if((e.key==='Enter'||e.key===' ')&&!e.repeat){ fn(1); setTimeout(()=>fn(0),120); } }); b.addEventListener('contextmenu',e=>e.preventDefault()); }
