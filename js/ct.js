// CT-Physik auf echten HU-Daten: Reformatierung, Lagefehler, Rauschen, Bewegung, Metallartefakt, Topogramm (DRR)
export const META={shape:[176,396,344],sp:[1,.5,.5]};
const [NZ,NY,NX]=META.shape, vols={}, pend={}, prog={weichteil:0,knochen:0};
export const CX=171.5, CY=205, CZ=88; // Drehpunkt in Voxeln
export function progress(){ return prog; }
export function load(k){ if(pend[k]) return pend[k]; return pend[k]=new Promise((ok,no)=>{ const w=new Worker('js/ctworker.js'); w.onmessage=e=>{ const d=e.data; if(d.p!=null) prog[k]=d.p; else if(d.v){ vols[k]=d.v; prog[k]=1; ok(d.v); w.terminate(); } else { delete pend[k]; no(Error(d.err)); w.terminate(); } }; w.onerror=e=>{ delete pend[k]; no(Error('CT-Daten: '+e.message)); }; w.postMessage({url:new URL(`assets/ct/kopf_${k}.hu`,document.baseURI).href,shape:META.shape}); }); }
export const vol=k=>vols[k]; export const frei=()=>{ for(const k of ['weichteil','knochen']){ delete vols[k]; delete pend[k]; prog[k]=0; } };
// Gaußsches Rauschfeld (kachelbar 64^3), weich bzw. hart gefiltert
let N1,N2; function noiseInit(){ if(N1) return; let s=12345; const r=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; }; const g=new Float32Array(262144); for(let i=0;i<g.length;i++) g[i]=Math.sqrt(-2*Math.log(r()+1e-9))*Math.cos(6.2832*r()); N2=g; N1=new Float32Array(g.length); for(let z=0;z<64;z++) for(let y=0;y<64;y++) for(let x=0;x<64;x++){ let a=0; for(let j=-1;j<2;j++) for(let i=-1;i<2;i++) a+=g[z*4096+((y+j)&63)*64+((x+i)&63)]*(i&&j?.5:i||j?.75:1); N1[z*4096+y*64+x]=a/2.06; } }
const rad=a=>a*Math.PI/180;
/* acq: {roll,yaw,pitch (Grad), dy (mm Tischhöhe), sLo,sHi (mm), kV,mAs, motion (mm), metal:bool, pitchF} */
export function matrix(q){ const r=rad(q.roll||0),y=rad(q.yaw||0),p=rad(q.pitch||0),c=Math.cos,s=Math.sin; // mm-Raum (x,y,z); Reihenfolge Neigung um AP(y), Drehung um Längsachse(z), Kinn um Quer(x)
  const Ry=[c(r),0,s(r),0,1,0,-s(r),0,c(r)],Rz=[c(y),-s(y),0,s(y),c(y),0,0,0,1],Rx=[1,0,0,0,c(p),-s(p),0,s(p),c(p)]; const m=(A,B)=>{ const o=[]; for(let i=0;i<3;i++) for(let j=0;j<3;j++) o.push(A[i*3]*B[j]+A[i*3+1]*B[3+j]+A[i*3+2]*B[6+j]); return o; }; return m(m(Rx,Ry),Rz); }
const fkV=k=>({80:1.38,100:1.15,120:1,140:.92}[k]||1), fSoft=k=>({80:1.18,100:1.07,120:1,140:.95}[k]||1);
export function noiseSigma(q){ // zusätzliches Rauschen (HU, 1 mm) gegenüber der Originalaufnahme (120 kV, 180 mAs real, 1 mm)
  const eff=q.mAs*Math.pow(q.kV/120,2.6)*Math.pow(1-Math.min(.6,Math.abs(q.dy||0)/160),2); const v=180/Math.max(8,eff)-1; return v>0?Math.sqrt(v):0; }
export const SIZE={ax:[NX,NY],kor:[NX,NZ],sag:[NY,NZ]};
export function slice(kern,plane,idx,thick,q,out){
  const v=vols[kern]; noiseInit(); const M=matrix(q), hard=kern==='knochen', [W,H]=SIZE[plane]; out=out&&out.length===W*H?out:new Float32Array(W*H); out.fill(0);
  const sig=noiseSigma(q)*(hard?55:7.5), Nf=hard?N2:N1, step=plane==='ax'?1:.5, n=Math.max(1,Math.round(thick/step)); const kb=fkV(q.kV), ks=fSoft(q.kV);
  const poses=[[0,0,0,1]]; if(q.motion>0){ poses[0][3]=.5; poses.push([q.motion*1.5,q.motion*.6,0,.3],[-q.motion*.7,q.motion,0,.2]); }
  const dyV=(q.dy||0)/.5;
  for(let k=0;k<n;k++){ const off=(k-(n-1)/2)*step;
    for(let P=0;P<poses.length;P++){ const [mx,my,mz,wt]=poses[P];
      let o=0; for(let b=0;b<H;b++){ for(let a=0;a<W;a++,o++){ let X,Y,Z; if(plane==='ax'){ X=a;Y=b;Z=idx+off; } else if(plane==='kor'){ X=a;Y=idx+off/.5;Z=NZ-1-b; } else { X=idx+off/.5;Y=a;Z=NZ-1-b; }
        if(Z<q.sLo-.01||Z>q.sHi+.01){ out[o]+=-3000*wt/n; continue; }
        const px=(X-CX)*.5+mx,py=(Y-CY-dyV)*.5+my,pz=(Z-CZ)+mz; const x=(M[0]*px+M[1]*py+M[2]*pz)*2+CX,y=(M[3]*px+M[4]*py+M[5]*pz)*2+CY,z=(M[6]*px+M[7]*py+M[8]*pz)+CZ;
        let h=-1000; if(x>=0&&y>=0&&z>=0&&x<NX-1&&y<NY-1&&z<NZ-1){ const xi=x|0,yi=y|0,zi=z|0,fx=x-xi,fy=y-yi,fz=z-zi; let i=(zi*NY+yi)*NX+xi; const j=i+NX*NY; const e=(v[i]*(1-fx)+v[i+1]*fx)*(1-fy)+(v[i+NX]*(1-fx)+v[i+NX+1]*fx)*fy; h=fz<.002?e:e*(1-fz)+((v[j]*(1-fx)+v[j+1]*fx)*(1-fy)+(v[j+NX]*(1-fx)+v[j+NX+1]*fx)*fy)*fz; }
        if(h>150) h=150+(h-150)*kb; else if(h>0&&h<100&&ks!==1) h=32+(h-32)*ks;
        if(sig&&h>-900) h+=sig*Nf[((Z&63)<<12)|((Y&63)<<6)|(X&63)];
        out[o]+=h*wt/n; } } } }
  if(q.metal) addMetal(out,plane,idx,thick,q);
  return out; }
// Metallartefakt: Projektion zweier Metallteile (Ohrringe) in 180 Winkeln, Strahlaufhärtungsfehler, gefilterte Rückprojektion des Fehlers
export const metallfeld=()=>metalField(); export const MZ_METALL=30;
let MA; const MP=[[22,222],[318,214]], MZ=30;
function metalField(){ if(MA) return MA; const A=180,D=560,sino=new Float32Array(A*D),c=Math.cos,s=Math.sin; for(let a=0;a<A;a++){ const t=a*Math.PI/A; for(let d=0;d<D;d++){ let p=0; for(const [x,y] of MP){ const u=(x-CX)*c(t)+(y-CY)*s(t)-(d-D/2); if(Math.abs(u)<4) p+=2*Math.sqrt(16-u*u); } sino[a*D+d]=p>0?-(p*p*1.1+p*7*Math.pow((Math.sin(a*127.1+3.7)*43758.5453%1+1)%1,3)):0; } }
  const f=new Float32Array(A*D); for(let a=0;a<A;a++) for(let d=0;d<D;d++){ let r=0; for(let k=-40;k<=40;k++){ const e=d-k; if(e<0||e>=D) continue; const v=sino[a*D+e]; if(v) r+=v*(k===0?.25:k&1?-1/(Math.PI*Math.PI*k*k):0); } f[a*D+d]=r; }
  MA=new Float32Array(NX*NY); const cs=[],sn=[]; for(let a=0;a<A;a++){ cs.push(c(a*Math.PI/A)); sn.push(s(a*Math.PI/A)); } for(let y=0;y<NY;y++) for(let x=0;x<NX;x++){ let r=0; for(let a=0;a<A;a++){ const u=(x-CX)*cs[a]+(y-CY)*sn[a]+D/2; const i=u|0; r+=f[a*D+i]*(1-u+i)+f[a*D+i+1]*(u-i); } MA[y*NX+x]=r*Math.PI/A*85; } for(const [mx,my] of MP) for(let j=-4;j<5;j++) for(let i=-4;i<5;i++) if(i*i+j*j<14) MA[(my+j)*NX+mx+i]=4000; return MA; }
function addMetal(out,plane,idx,thick){ const F=metalField(), wz=z=>Math.max(0,1-Math.abs(z-MZ)/4.5); if(plane==='ax'){ const w=wz(idx); if(w) for(let i=0;i<out.length;i++) if(out[i]>-2000) out[i]+=F[i]*w; } else { const [W,H]=SIZE[plane]; const fi=Math.max(0,Math.min((plane==='kor'?NY:NX)-1,Math.round(idx))); for(let b=0;b<H;b++){ const w=wz(NZ-1-b); if(w) for(let a=0;a<W;a++) if(out[b*W+a]>-2000) out[b*W+a]+=(plane==='kor'?F[fi*NX+a]:F[a*NX+fi])*w; } } }
export function hu(kern,x,y,z){ return vols[kern][(z*NY+y)*NX+x]; }
// Seitliches Topogramm: Summe der Schwächung entlang x. Zeilen: s von sTop abwärts (1 mm), Spalten y (1 mm)
export function topogram(q,sTop,len){ const v=vols.weichteil,M=matrix(q),W=198,H=len,o=new Float32Array(W*H); for(let r=0;r<H;r++){ const S=sTop-r; for(let c=0;c<W;c++){ let a=0; for(let k=0;k<172;k+=1){ const px=(k*2-CX)*.5,py=(c*2-CY-(q.dy||0)*2)*.5,pz=S-CZ; const x=((M[0]*px+M[1]*py+M[2]*pz)*2+CX)|0,y=((M[3]*px+M[4]*py+M[5]*pz)*2+CY)|0,z=(M[6]*px+M[7]*py+M[8]*pz+CZ)|0; if(x<0||y<0||z<0||x>=NX||y>=NY||z>=NZ) continue; const h=v[(z*NY+y)*NX+x]; a+=h>130?(h+1000)*1.35+(h-130)*.9:h+1000; } o[r*W+c]=a/1000; } } return {W,H,d:o}; }
