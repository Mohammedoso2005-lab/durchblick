// CT-Volumen der Körperfälle: laden, harten Kernel berechnen, Speicher freigeben
const V={}, P={}, F={}; const key=(id,k)=>id+'/'+k;
export function lade(D,k='weichteil'){ const q=key(D.id,k); if(P[q]) return P[q]; F[q]=0; return P[q]=new Promise((ok,no)=>{ const w=new Worker('js/ctworker.js'),aus=e=>{ delete P[q]; w.terminate(); no(Error(e)); }; w.onmessage=e=>{ const d=e.data; if(d.p!=null) F[q]=d.p; else if(d.v){ F[q]=1; w.terminate(); if(P[q]) V[q]=d.v; ok(d.v); } else aus(d.err); }; w.onerror=e=>aus('CT-Daten: '+e.message); w.postMessage({url:new URL(`assets/ct/${D.id}.hu`,document.baseURI).href,shape:[...D.vol.n].reverse(),stufe:4,scharf:k==='knochen'?.9:0}); }); }
export const vol=(D,k='weichteil')=>V[key(D.id,k)], fort=(D,k='weichteil')=>F[key(D.id,k)]||0;
export function frei(behalte){ for(const q in P) if(!behalte||!q.startsWith(behalte+'/')){ delete P[q]; delete V[q]; delete F[q]; } }
