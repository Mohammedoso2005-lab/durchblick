import fs from 'fs'; import zlib from 'zlib'; import * as R from '../../js/roe_modell.js';
const A=new URL('../../assets/xray/',import.meta.url).pathname;
export function lade(){ const j=JSON.parse(fs.readFileSync(A+'hand.json')),M=R.modell(j),raw=zlib.gunzipSync(fs.readFileSync(A+'hand.vol')); let o=0; const vols=M.seg.map(s=>{ const n=s.s[0]*s.s[1]*s.s[2],[NZ,NY,NX]=s.s; const v=new Uint16Array(n),d=new Int32Array(NX*NY); for(let i=0;i<n;i++){ const z=raw[o+i]|raw[o+n+i]<<8; const e=(z>>1)^-(z&1),x=i%NX,y=((i/NX)|0)%NY; const p=x?v[i-1]:0,u=y?v[i-NX]:0; v[i]=e+((p+u)>>1); } const l=raw.subarray(o+2*n,o+3*n); o+=3*n; return {v,l}; });
  const h=zlib.gunzipSync(fs.readFileSync(A+'hand.haut')),nv=j.haut[0],pos=new Uint16Array(h.buffer.slice(h.byteOffset,h.byteOffset+nv*6)),ix=h.subarray(nv*6,nv*9); const pt={}; M.seg.forEach(s=>pt[s.n]=[]); for(let i=0;i<nv;i+=5) pt[M.seg[ix[i*3]].n].push(pos[i*3+2]/32,pos[i*3+1]/32,pos[i*3]/32); return {M,vols,pt,j}; }
export { R };
