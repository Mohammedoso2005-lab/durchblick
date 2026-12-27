// Figuren: Rocketbox-GLB, Animationsbibliothek, Zwei-Knochen-IK, Mimik
import * as T from 'three';
const V=()=>new T.Vector3(), Q=()=>new T.Quaternion();
const loader=new T.GLTFLoader(), texl=new T.TextureLoader();
const libs={}, files={}, texc={};
export const laser={uLaser:{value:new T.Vector4(0,0,0,0)}}; // x, y, z, an
// Lichtvisier der Röntgenröhre: uFo = Brennfleck (w: an), uFx = halbe Feldgröße / Abstand, Kippung
export const feldU={uFo:{value:new T.Vector4(0,0,0,0)},uFx:{value:new T.Vector4(.1,.1,0,0)}};
export const FELD={kopf:'\nuniform vec4 uFo,uFx;',code:`
 if(uFo.w>.5){ vec3 q=vWP-uFo.xyz; float cw=cos(uFx.z),sw=sin(uFx.z),t=dot(q,vec3(0.,-cw,-sw)); if(t>.3){ vec2 p=vec2(q.x,dot(q,vec3(0.,sw,-cw)))/t; vec2 a=smoothstep(uFx.xy+.0011,uFx.xy-.0011,abs(p)); float k=smoothstep(.0007,.0016,min(abs(p.x),abs(p.y))); outgoingLight+=diffuseColor.rgb*vec3(.95,.86,.52)*a.x*a.y*(k*1.1-.35*(1.-k)); } }`};
export const loadLib=sex=>libs[sex]=libs[sex]||ladeLib(sex); // Versprechen merken, sonst lädt jede Figur dieselbe Datei erneut
async function ladeLib(sex){
  const b=await (await fetch(`assets/char/anim_${sex}.bin`)).arrayBuffer(), dv=new DataView(b), n=dv.getUint32(0,true);
  const h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))); h.buf=b; h.base=4+n; h.by={}; h.clips.forEach(c=>h.by[c.n]=c); return h;
}
const san=s=>s.replace(/ /g,'_');
function makeClip(lib,name,kY){
  const c=lib.by[name]; if(!c) throw Error('Clip fehlt: '+name);
  const B=lib.names.length, st=28+B*8, dv=new DataView(lib.buf,lib.base+c.o), F=c.f, times=new Float32Array(F), pos=new Float32Array(F*3), rq=new Float32Array(F*4), qs=lib.names.map(()=>new Float32Array(F*4));
  for(let f=0;f<F;f++){ times[f]=f/lib.fps; const o=f*st;
    for(let i=0;i<3;i++) pos[f*3+i]=dv.getFloat32(o+i*4,true)*(i==1?kY:1);
    for(let i=0;i<4;i++) rq[f*4+i]=dv.getFloat32(o+12+i*4,true);
    for(let b=0;b<B;b++) for(let i=0;i<4;i++) qs[b][f*4+i]=dv.getInt16(o+28+b*8+i*2,true)/32767; }
  // Gehen: Die Figur bewegt das Spiel. Der Weg im Clip muss raus, sonst läuft der Körper voraus und springt je Schleife zurück. Der Rest zwischen letztem und erstem Bild wird verteilt.
  if(name.startsWith('walk_')&&name!=='walk_start'){ const L=F-1; for(let i=0;i<3;i++){ const w=pos[L*3+i]-pos[i]; for(let f=0;f<F;f++) pos[f*3+i]-=w*f/L; } const e=new T.Quaternion(),a=Q(),z=Q(),k=Q(); for(const A of [rq,...qs]){ a.fromArray(A,0).normalize(); z.fromArray(A,L*4).normalize(); if(a.dot(z)<0) a.set(-a.x,-a.y,-a.z,-a.w); const d=z.clone().invert().multiply(a); for(let f=0;f<F;f++){ k.fromArray(A,f*4).normalize().multiply(Q().copy(e).slerp(d,f/L)).toArray(A,f*4); } } }
  // Aufstehen und Hinsetzen: Den Weg der Hüfte trägt die Figur selbst (siehe update), so gibt es am Ende kein Zurückrutschen.
  let weg=null; if(name==='sit_stand_up_chair_01'||name==='sit_down_chair_01'){ weg=new Float32Array(F*2); for(let f=0;f<F;f++){ weg[f*2]=pos[f*3]; weg[f*2+1]=pos[f*3+2]; pos[f*3]=pos[f*3+2]=0; } }
  const tr=[new T.VectorKeyframeTrack('Bip01.position',times,pos),new T.QuaternionKeyframeTrack('Bip01.quaternion',times,rq),...lib.names.map((n,b)=>new T.QuaternionKeyframeTrack(san(n)+'.quaternion',times,qs[b]))];
  const k=new T.AnimationClip(name,-1,tr); k.move=c.move; k.weg=weg; return k;
}
function tex(n,srgb){ const k=n; if(!texc[k]){ const t=texl.load(`assets/char/${n}.webp`); t.flipY=false; if(srgb)t.colorSpace=T.SRGBColorSpace; t.anisotropy=4; t.wrapS=t.wrapT=T.RepeatWrapping; texc[k]=t; } return texc[k]; }
export class Figur{
  static async lade(id,sex,ohne){ // ohne: Bauteile weglassen, z. B. Haube und Mundschutz
    const lib=await loadLib(sex); files[id]=files[id]||loader.loadAsync(`assets/char/${id}.glb`); const g=await files[id];
    const f=new Figur(); f.id=id; f.sex=sex; f.lib=lib; f.obj=new T.Group(); f.obj.name=id; const m=T.cloneSkinned(g.scene); f.obj.add(m); f.model=m; f.bones={}; f.meshes=[]; f.mats=[];
    if(ohne){ const weg=[]; m.traverse(o=>{ if(o.isMesh&&ohne.test([].concat(o.material)[0].name)) weg.push(o); }); weg.forEach(o=>o.removeFromParent()); }
    m.traverse(o=>{ if(o.isBone||o.name==='Bip01') f.bones[o.name.replace(/^Bip01_?/,'')||'root']=o;
      if(o.isMesh){ o.castShadow=true; o.receiveShadow=true; o.frustumCulled=false; f.meshes.push(o); const mk=q=>{ const n=q.name, op=/opacity/.test(n), body=/body/.test(n);
        const p=new T.MeshStandardMaterial({name:n,map:tex(n+'_color',true),roughness:body?.82:op?.7:.58,metalness:0,envMapIntensity:1});
        if(!op){ p.normalMap=tex(n+'_normal'); p.normalScale.set(.8,.8); } else { p.alphaTest=.42; p.side=T.DoubleSide; }
        p.onBeforeCompile=s=>{ Object.assign(s.uniforms,feldU,{uLaser:laser.uLaser}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <fog_vertex>','#include <fog_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
          s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWP; uniform vec4 uLaser;'+FELD.kopf).replace('#include <opaque_fragment>',LASER+FELD.code+'\n#include <opaque_fragment>'); };
        p.customProgramCacheKey=()=>'fig'+op; f.mats.push(p); return p; };
        o.material=Array.isArray(o.material)?o.material.map(mk):mk(o.material); } });
    f.morph=f.meshes.filter(o=>o.morphTargetDictionary); 
    f.obj.updateMatrixWorld(true); f.restY=f.bones.root.position.y;
    const idle=lib.by.idle_neutral_01||lib.by.idle_breathe_01; const y0=new DataView(lib.buf,lib.base+idle.o).getFloat32(4,true); f.kY=f.restY/y0;
    const bb=new T.Box3().setFromObject(m); f.h=bb.max.y; f.mixer=new T.AnimationMixer(m); f.acts={}; f.cur=null; f.ik={L:{w:0,to:0,p:V(),dir:null},R:{w:0,to:0,p:V(),dir:null}}; f.head={yaw:0,pitch:0,roll:0,w:1}; f.blink=2+Math.random()*3; f.speak=0; f.smile=0; f.t=Math.random()*9; f.vel=0;
    return f;
  }
  // Figur samt Texturen aus dem Speicher nehmen
  weg(){ this.obj.removeFromParent(); this.mixer.stopAllAction(); for(const m of this.mats){ for(const t of [m.map,m.normalMap]) if(t){ t.dispose(); for(const k in texc) if(texc[k]===t) delete texc[k]; } m.dispose(); } for(const o of this.meshes) o.geometry.dispose(); delete files[this.id]; }
  act(n){ if(!this.acts[n]) this.acts[n]=this.mixer.clipAction(makeClip(this.lib,n,this.kY)); return this.acts[n]; }
  play(n,{fade=.3,loop=true,speed=1,at=0}={}){
    if(this.curN===n&&loop){ this.cur.timeScale=speed; return; } const a=this.act(n); a.reset(); a.timeScale=speed; a.setLoop(loop?T.LoopRepeat:T.LoopOnce); a.clampWhenFinished=true; a.time=at; a.enabled=true; a.setEffectiveWeight(1); a.play();
    if(this.cur&&this.cur!==a){ this.cur.crossFadeTo(a,fade,false); } this.cur=a; this.curN=n; return a.getClip().duration/speed; }
  setEnv(t,k=1){ if(this.env===t) return; this.env=t; for(const m of this.mats){ m.envMap=t; m.envMapIntensity=k; m.needsUpdate=!m._e; m._e=1; } }
  hand(s,p,dir,ruecken){ const k=this.ik[s]; k.ell=null; if(p){ k.p.copy(p); k.to=1; k.dir=dir||null; k.back=ruecken; } else k.to=0; } // dir: Fingerrichtung, ruecken: Richtung des Handrückens
  hands(p){ this.hand('L',p); this.hand('R',p); }
  wpos(b,out=V()){ return this.bones[b].getWorldPosition(out); }
  update(dt){
    this.t+=dt; this.mixer.update(dt); const m=this.model;
    const wg=this.cur&&this.cur.getClip().weg; if(wg){ const q=Math.min(wg.length/2-1,this.cur.time*this.lib.fps),i=Math.min(wg.length/2-2,q|0),k=q-i,x=wg[i*2]+(wg[i*2+2]-wg[i*2])*k,z=wg[i*2+1]+(wg[i*2+3]-wg[i*2+1])*k; if(this.wegN!==this.cur){ this.wegN=this.cur; this.wx=this.wz=0; } const dx=x-this.wx,dz=z-this.wz,r=this.obj.rotation.y; this.wx=x; this.wz=z; this.obj.position.x+=Math.cos(r)*dx+Math.sin(r)*dz; this.obj.position.z+=Math.cos(r)*dz-Math.sin(r)*dx; } else this.wegN=null;
    const H=this.bones.Head,N=this.bones.Neck; const h=this.head;
    if(h.yaw||h.pitch||h.roll){ m.updateWorldMatrix(true,true); const up=V().set(0,1,0).applyQuaternion(this.obj.quaternion), fw=V().set(0,0,1).applyQuaternion(this.obj.quaternion), rt=V().crossVectors(up,fw);
      const d=Q().setFromAxisAngle(up,h.yaw).multiply(Q().setFromAxisAngle(rt,h.pitch)).multiply(Q().setFromAxisAngle(fw,h.roll)); rotW(H,d); }
    const kn=this.knieZiel||0; this.knie=(this.knie||0)+(kn-(this.knie||0))*Math.min(1,dt*4); if(this.knie>.01){ m.updateWorldMatrix(true,true); const rt=V().set(1,0,0).applyQuaternion(this.obj.quaternion); for(const s of ['L','R']){ rotW(this.bones[s+'_Thigh'],Q().setFromAxisAngle(rt,-.42*this.knie)); this.bones[s+'_Thigh'].updateWorldMatrix(false,true); rotW(this.bones[s+'_Calf'],Q().setFromAxisAngle(rt,.80*this.knie)); } }
    if(this.beine&&this.beine.w>0){ const g=this.beine; m.updateWorldMatrix(true,true); for(const s of ['L','R']){ const a=this.bones[s+'_Thigh'],b=this.bones[s+'_Calf'],c=this.bones[s+'_Foot']; const ri=(x,y,z)=>{ const d=y.getWorldPosition(V()).sub(x.getWorldPosition(V())).normalize(); rotW(x,Q().slerp(Q().setFromUnitVectors(d,z),g.w)); x.updateWorldMatrix(false,true); }; ri(a,b,g.ober); ri(b,c,g.unter); } }
    for(const s of ['L','R']){ const k=this.ik[s]; const nah=k.to&&(k.ell||this.wpos(s+'_UpperArm').distanceTo(k.p)<.66)?1:0; k.w+=(nah-k.w)*Math.min(1,dt*7); // nur greifen, was erreichbar ist
      if(k.w>.01) this.solve(s,k.p,k.w); }
    this.blink-=dt; let b=0; if(this.blink<.16) b=1-Math.abs(this.blink-.08)/.08; if(this.blink<0) this.blink=2+Math.random()*4; if(this.closeEyes) b=1;
    const talk=this.speak>0?(.35+.35*Math.sin(this.t*17)+.3*Math.sin(this.t*29+1)):0; this.speak=Math.max(0,this.speak-dt);
    for(const o of this.morph){ const D=o.morphTargetDictionary,I=o.morphTargetInfluences; I[D.AU_45_Blink]=b; I[D.AA_VI_10_aa]=Math.max(0,talk)*.65; I[D.AA_VI_14_U]=this.speak>0?Math.max(0,Math.sin(this.t*11))*.4:0; I[D.AU_12_LipCornerPuller]=this.smile; I[D.AU_04_BrowLowerer]=this.worry||0; }
  }
  solve(s,tgt,w){
    const a=this.bones[s+'_UpperArm'],b=this.bones[s+'_Forearm'],c=this.bones[s+'_Hand']; a.updateWorldMatrix(true,true);
    const A=a.getWorldPosition(V()),B=b.getWorldPosition(V()),C=c.getWorldPosition(V()); const t=C.clone().lerp(tgt,w); const l1=A.distanceTo(B),l2=B.distanceTo(C); let d=t.distanceTo(A); const mx=(l1+l2)*.985; if(d>mx){ t.sub(A).multiplyScalar(mx/d).add(A); d=mx; } d=Math.max(d,Math.abs(l1-l2)+.02);
    const ab=B.clone().sub(A).normalize(), bc=C.clone().sub(B).normalize(); let ax=V().crossVectors(ab,bc); 
    const fw=V().set(0,0,1).applyQuaternion(this.obj.quaternion), up=V().set(0,1,0).applyQuaternion(this.obj.quaternion); const pole=up.clone().multiplyScalar(-1).addScaledVector(fw,-.35).addScaledVector(V().crossVectors(up,fw),s==='L'?.35:-.35);
    if(ax.lengthSq()<1e-4) ax.crossVectors(pole,ab); ax.normalize();
    const want=Math.PI-Math.acos(T.MathUtils.clamp((l1*l1+l2*l2-d*d)/(2*l1*l2),-1,1)), have=ab.angleTo(bc); rotW(b,Q().setFromAxisAngle(ax,want-have)); b.updateWorldMatrix(false,true);
    c.getWorldPosition(C); rotW(a,Q().setFromUnitVectors(C.sub(A).normalize(),t.clone().sub(A).normalize())); a.updateWorldMatrix(false,true);
    // Ellenbogen zur natürlichen Seite drehen
    b.getWorldPosition(B); const n=t.clone().sub(A).normalize(); const e=B.clone().sub(A); e.addScaledVector(n,-e.dot(n)); const p=pole.addScaledVector(n,-pole.dot(n)); if(e.lengthSq()>1e-5&&p.lengthSq()>1e-5){ e.normalize();p.normalize(); let an=Math.acos(T.MathUtils.clamp(e.dot(p),-1,1)); if(V().crossVectors(e,p).dot(n)<0) an=-an; rotW(a,Q().setFromAxisAngle(n,an*w)); a.updateWorldMatrix(false,true); }
    const k=this.ik[s]; if(k.ell){ const zi=(x,y,z)=>{ const o=x.getWorldPosition(V()); rotW(x,Q().slerp(Q().setFromUnitVectors(y.getWorldPosition(V()).sub(o).normalize(),z.clone().sub(o).normalize()),w)); x.updateWorldMatrix(false,true); }; zi(a,b,k.ell); zi(b,c,tgt); } if(k.dir){ const g=q=>this.bones[s+'_Finger'+q].getWorldPosition(V()), h=c.getWorldPosition(V()); const f=g(2).sub(h).normalize(), z=g(1).sub(g(4)); const bk=V().crossVectors(f,z).multiplyScalar(s==='R'?1:-1).normalize(); const B0=basis(f,bk),B1=basis(k.dir.clone().normalize(),k.back.clone()); const dq=Q().setFromRotationMatrix(B1.multiply(B0.invert())); rotW(c,Q().slerp(dq,w)); c.updateWorldMatrix(false,true); }
  }
}
const basis=(f,b)=>{ const x=V().crossVectors(b,f).normalize(), y=V().crossVectors(f,x); return new T.Matrix4().makeBasis(x,y,f); };
function rotW(bone,dq){ const pw=bone.parent.getWorldQuaternion(Q()), w=bone.getWorldQuaternion(Q()); bone.quaternion.copy(pw.invert().multiply(dq).multiply(w)); }
export const LASER=`
 if(uLaser.w>.5){ vec3 q=abs(vWP-uLaser.xyz); float e=.0011; float n=0.; float fr=smoothstep(.62,.5,abs(vWP.x-uLaser.x))*smoothstep(.9,.7,vWP.z-uLaser.z);
  n+=(1.-smoothstep(e,e*2.4,q.z)); n+=(1.-smoothstep(e,e*2.4,q.x))*step(uLaser.y-.02,vWP.y)*step(uLaser.z-.12,vWP.z); n+=(1.-smoothstep(e,e*2.4,q.y))*step(uLaser.z-.12,vWP.z);
  outgoingLight+=vec3(3.2,.08,.05)*min(n,1.)*fr; }`;
