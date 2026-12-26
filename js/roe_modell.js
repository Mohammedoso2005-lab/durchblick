// Gelenkmodell und Röntgenphysik auf echten CT-Daten. Reine Rechnung (läuft im Worker, im Spiel und in den Tests).
// Weltachsen in mm: X = Bild rechts, Y = Richtung Finger, Z = nach oben zur Röhre. Detektoroberfläche Z = 0.
const R3=Math.PI/180;
export const mul=(a,b)=>{ const o=new Array(12); for(let i=0;i<3;i++) for(let j=0;j<4;j++) o[i*4+j]=a[i*4]*b[j]+a[i*4+1]*b[4+j]+a[i*4+2]*b[8+j]+(j===3?a[i*4+3]:0); return o; };
export const ap=(m,p)=>[m[0]*p[0]+m[1]*p[1]+m[2]*p[2]+m[3],m[4]*p[0]+m[5]*p[1]+m[6]*p[2]+m[7],m[8]*p[0]+m[9]*p[1]+m[10]*p[2]+m[11]];
export const dr=(m,p)=>[m[0]*p[0]+m[1]*p[1]+m[2]*p[2],m[4]*p[0]+m[5]*p[1]+m[6]*p[2],m[8]*p[0]+m[9]*p[1]+m[10]*p[2]];
export const inv=m=>{ const [a,b,c,x,d,e,f,y,g,h,i,z]=m,A=e*i-f*h,B=f*g-d*i,C=d*h-e*g,q=1/(a*A+b*B+c*C); const r=[A*q,(c*h-b*i)*q,(b*f-c*e)*q,0,B*q,(a*i-c*g)*q,(c*d-a*f)*q,0,C*q,(b*g-a*h)*q,(a*e-b*d)*q,0]; const t=dr(r,[x,y,z]); r[3]=-t[0];r[7]=-t[1];r[11]=-t[2]; return r; };
export const tr=(x,y,z)=>[1,0,0,x,0,1,0,y,0,0,1,z];
export const rot=(n,deg)=>{ const l=Math.hypot(...n),[x,y,z]=n.map(v=>v/l),c=Math.cos(deg*R3),s=Math.sin(deg*R3),t=1-c; return [t*x*x+c,t*x*y-s*z,t*x*z+s*y,0,t*x*y+s*z,t*y*y+c,t*y*z-s*x,0,t*x*z-s*y,t*y*z+s*x,t*z*z+c,0]; };
const cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], nrm=a=>{ const l=Math.hypot(...a); return a.map(v=>v/l); };
const um=(c,m)=>mul(mul(tr(...c),m),tr(-c[0],-c[1],-c[2]));
const rahmen=(a,n)=>{ a=nrm(a); const k=dot(n,a); n=nrm(n.map((v,i)=>v-k*a[i])); const b=cr(a,n); return [a[0],n[0],b[0],0,a[1],n[1],b[1],0,a[2],n[2],b[2],0]; };
const T=m=>[m[0],m[4],m[8],0,m[1],m[5],m[9],0,m[2],m[6],m[10],0];
// Metadaten vorbereiten: alles aus Voxeln (z,y,x) in mm des Handsystems
export function modell(j){ const f=j.frame,mm=j.mm; const v2h=[f.ac[2]*mm,f.ac[1]*mm,f.ac[0]*mm,0,f.di[2]*mm,f.di[1]*mm,f.di[0]*mm,0,-f.no[2]*mm,-f.no[1]*mm,-f.no[0]*mm,0]; const c=dr(v2h,[f.c[2],f.c[1],f.c[0]]); v2h[3]=-c[0];v2h[7]=-c[1];v2h[11]=-c[2]; // Eingabe (x,y,z) Voxel
  const P=p=>ap(v2h,[p[2],p[1],p[0]]), V=p=>nrm(dr(v2h,[p[2],p[1],p[0]])); const J={}; for(const k in j.J){ const q=j.J[k]; J[k]={c:P(q.c),n:q.n&&V(q.n),flex:q.flex||0}; } const ax={},cen={}; for(const k in j.ax) ax[k]=V(j.ax[k]); for(const k in j.cen) cen[k]=P(j.cen[k]);
  for(let i=2;i<6;i++) for(const s of ['pp','mp','dp']){ const n=J[s+i].n; if(n[0]>0) J[s+i].n=n.map(v=>-v); } { const s=dot(cr(ax.mc1,ax.dp1),J.pp1.n)<0?-1:1; for(const k of ['pp1','dp1']) J[k].n=J[k].n.map(v=>v*s); }
  return {zug:j.zug||{},seg:j.seg,bones:j.bones,v2h,J,ax,cen,mm}; }
export const HALTUNG={flex:0,spreiz:.6,daumen:1,roll:0,kipp:0,gier:0,x:0,y:0,hoch:0,seite:'R'};
// Gelenkspalt: Beim rechnerischen Strecken rutschten die Knochen ineinander. Tabelle [Winkel, Verschiebung mm] je Gelenk aus tools/xray/spalt.mjs
const zug=(M,k,w)=>{ const t=M.zug[k]; if(!t) return tr(0,0,0); let z=t[0][1]; for(let i=1;i<t.length;i++){ const [a,u]=t[i-1],[b,v]=t[i]; if(w>=b) z=v; else if(w>a){ z=u+(v-u)*(w-a)/(b-a); break; } } const a=M.ax[k]; return tr(a[0]*z,a[1]*z,a[2]*z); };
const AZ=[[-3,-13],[0,-1],[3,9],[8,21]];
// Matrizen je Segment. flex: Fingerbeugung in Grad (Grundgelenk 0,6-fach, Mittelgelenk 1-fach, Endgelenk 0,5-fach); roll: Daumenseite angehoben (Grad); gier: Drehung auf dem Detektor; kipp: Handgelenk angehoben
export function pose(M,h){ h={...HALTUNG,...h}; const S={}; const g=mul(rot([0,1,0],h.roll),rot([1,0,0],-h.kipp-5)); S.hand=tr(0,0,0); S.arm=S.hand; const J=M.J,ax=M.ax;
  for(let i=2;i<6;i++){ const [a0,a1]=AZ[i-2],az=(a0+(a1-a0)*h.spreiz)*R3, d=[Math.sin(az),Math.cos(az),0], n=[-Math.cos(az),Math.sin(az),0]; const Z=mul(rot(n,h.flex*.6+7),mul(rahmen(d,n),T(rahmen(ax['pp'+i],J['pp'+i].n)))); S['pp'+i]=mul(um(J['pp'+i].c,Z),zug(M,'pp'+i,h.flex)); S['mp'+i]=mul(S['pp'+i],um(J['mp'+i].c,mul(rot(J['mp'+i].n,h.flex+4-J['mp'+i].flex),zug(M,'mp'+i,h.flex)))); S['dp'+i]=mul(S['mp'+i],um(J['dp'+i].c,mul(rot(J['dp'+i].n,h.flex*.5+2-J['dp'+i].flex),zug(M,'dp'+i,h.flex)))); }
  const az=(-18-24*h.daumen)*R3,el=5*R3,t=[Math.sin(az)*Math.cos(el),Math.cos(az)*Math.cos(el),Math.sin(el)],a=ax.mc1,x=cr(a,t),w=Math.asin(Math.min(1,Math.hypot(...x)))/R3; S.mc1=um(J.mc1.c,w>.01?rot(x,w):tr(0,0,0)); S.pp1=mul(S.mc1,um(J.pp1.c,mul(rot(J.pp1.n,8+h.flex*.3-J.pp1.flex),zug(M,'pp1',h.flex)))); S.dp1=mul(S.pp1,um(J.dp1.c,mul(rot(J.dp1.n,4+h.flex*.4-J.dp1.flex),zug(M,'dp1',h.flex))));
  for(const k in S) S[k]=mul(g,S[k]); return S; }
// Auflage: tiefster Hautpunkt liegt auf (haut: Punkte je Segment in Voxeln), dann Lage auf dem Detektor, linke Hand als Spiegelung
export function lage(M,h,punkte){ h={...HALTUNG,...h}; const S=pose(M,h); let lo=1e9; const hw=ap(S.hand,M.cen.lunatum); for(const k in punkte){ const m=mul(S[k],M.v2h),q=punkte[k]; for(let i=0;i<q.length;i+=3){ const z=m[8]*q[i]+m[9]*q[i+1]+m[10]*q[i+2]+m[11]; if(z<lo){ if(k==='arm'&&hw[1]-(m[4]*q[i]+m[5]*q[i+1]+m[6]*q[i+2]+m[7])>18) continue; lo=z; } } } if(lo>1e8) lo=-4; lo+=8; // Ballen drückt sich 8 mm ein; der dicke Unterarm liegt hinter dem Detektor tiefer
  let g=mul(tr(0,0,-lo+h.hoch),tr(0,0,0)); if(h.seite==='L') g=mul([-1,0,0,0,0,1,0,0,0,0,1,0],g); g=mul(tr(h.x,h.y,0),mul(rot([0,0,1],h.gier),g)); const o={}; for(const k in S) o[k]=mul(g,S[k]); return o; }
// Linienintegrale: weich (g/cm³·mm) und Knochenanteil, dazu Knochen-Bitmaske je Bildpunkt
// q: {fokus:[x,y,z], x0,y0 (linke untere Ecke mm), W,H (Pixel), px (mm), cover (mm Abstand Oberfläche-Detektor)}
export function drr(M,vols,S,q,fort){ const {W,H,px}=q,n=W*H,P1=new Float32Array(n),P2=new Float32Array(n),B=new Uint32Array(n),F=q.fokus,zd=-(q.cover??8);
  M.seg.forEach((sg,si)=>{ const v=vols[si].v,l=vols[si].l,[NZ,NY,NX]=sg.s,m=inv(mul(S[sg.n],M.v2h)); const A=ap(m,F).map((e,i)=>e-sg.o[2-i]); const NXY=NX*NY;
    // Schatten des Kastens auf dem Detektor
    let a0=1e9,a1=-1e9,b0=1e9,b1=-1e9; const fw=mul(S[sg.n],M.v2h); for(let c=0;c<8;c++){ const p=ap(fw,[sg.o[2]+(c&1?NX:0),sg.o[1]+(c&2?NY:0),sg.o[0]+(c&4?NZ:0)]); const t=(F[2]-zd)/Math.max(1,F[2]-p[2]),u=F[0]+(p[0]-F[0])*t,w=F[1]+(p[1]-F[1])*t; a0=Math.min(a0,u);a1=Math.max(a1,u);b0=Math.min(b0,w);b1=Math.max(b1,w); }
    const i0=Math.max(0,Math.floor((a0-q.x0)/px)),i1=Math.min(W-1,Math.ceil((a1-q.x0)/px)),j0=Math.max(0,Math.floor((b0-q.y0)/px)),j1=Math.min(H-1,Math.ceil((b1-q.y0)/px));
    for(let j=j0;j<=j1;j++) for(let i=i0;i<=i1;i++){ const E=ap(m,[q.x0+(i+.5)*px,q.y0+(j+.5)*px,zd]); const dx=E[0]-sg.o[2]-A[0],dy=E[1]-sg.o[1]-A[1],dz=E[2]-sg.o[0]-A[2]; let t0=0,t1=1;
        if(dx){ let a=-A[0]/dx,b=(NX-1.001-A[0])/dx; if(a>b){ const c=a;a=b;b=c; } if(a>t0)t0=a; if(b<t1)t1=b; } if(dy){ let a=-A[1]/dy,b=(NY-1.001-A[1])/dy; if(a>b){ const c=a;a=b;b=c; } if(a>t0)t0=a; if(b<t1)t1=b; } if(dz){ let a=-A[2]/dz,b=(NZ-1.001-A[2])/dz; if(a>b){ const c=a;a=b;b=c; } if(a>t0)t0=a; if(b<t1)t1=b; }
        if(t1<=t0) continue; const len=Math.sqrt(dx*dx+dy*dy+dz*dz),st=Math.max(1,Math.ceil((t1-t0)*len/.7)),dt=(t1-t0)/st,dl=dt*len*M.mm; let s1=0,s2=0,bits=0; let x=A[0]+dx*(t0+dt/2),y=A[1]+dy*(t0+dt/2),z=A[2]+dz*(t0+dt/2); const ex=dx*dt,ey=dy*dt,ez=dz*dt;
        for(let k=0;k<st;k++,x+=ex,y+=ey,z+=ez){ const xi=x|0,yi=y|0,zi=z|0,o=zi*NXY+yi*NX+xi; if(x<0||y<0||z<0||xi>=NX-1||yi>=NY-1||zi>=NZ-1) continue; const fx=x-xi,fy=y-yi,fz=z-zi,gx=1-fx; const a=(v[o]*gx+v[o+1]*fx)*(1-fy)+(v[o+NX]*gx+v[o+NX+1]*fx)*fy,p=o+NXY,b=(v[p]*gx+v[p+1]*fx)*(1-fy)+(v[p+NX]*gx+v[p+NX+1]*fx)*fy; const d=a+(b-a)*fz; s1+=d; if(d>1110) s2+=d-1110; const L=l[(z+.5|0)*NXY+(y+.5|0)*NX+(x+.5|0)]; if(L) bits|=1<<(L-1); }
        const r=j*W+i; P1[r]+=s1*dl/1000; P2[r]+=s2*dl/1000; B[r]|=bits; }
    fort&&fort((si+1)/M.seg.length); }); return {P1,P2,B,W,H,px,x0:q.x0,y0:q.y0}; }
// Schwächungskoeffizienten je mm bei der wirksamen Energie (Wasser und Knochenanteil), aus Tabellenwerten für 28–60 keV angenähert
export const eff=kV=>20+.27*kV; // keV, etwa 2,5 mm Al Filterung
export const muW=kV=>.0193+.0114*Math.pow(35/eff(kV),3.0); export const muB=kV=>.0215*Math.pow(35/eff(kV),2.7)+.004;
// Einfallende Dosis (µGy am Detektor ohne Objekt) aus kV, mAs, Abstand
export const luft=(kV,mAs,fda)=>mAs*Math.pow(kV/55,2.6)*3.5*Math.pow(105/fda,2);
