# IDC/TCIA-Serie (als .npy plus .json) -> HU-Volumen fürs Spiel: Ausschnitt, Raster, Liege entfernt, 4-HU-Stufen.
# Aufruf: python ct_koerper.py fall quelle.npy meta.json ziel_ordner z0 z1 raster_mm [namen der Befundmasken, mit Komma]
import sys,json,gzip,numpy as np
from scipy import ndimage as nd
fall,src,meta,out,z0,z1,mm,*rest=sys.argv[1:]; mm=float(mm); I=json.load(open(meta)); v=np.load(src,mmap_mode='r'); z0,z1=int(z0),int(z1); z1=z1 if z1>0 else v.shape[0]
v=np.asarray(v[z0:z1]); sp=np.array([I['dz'][1],*I['px']])
# Körper suchen (grobes Raster), Liege und Kabel weg
k=max(1,int(round(2/sp[1]))); kz=max(1,int(round(2/sp[0]))); g=v[::kz,::k,::k]>-300; g=nd.binary_opening(g,iterations=3); l,n=nd.label(g); m=l==np.argmax(np.bincount(l.ravel())[1:])+1; m=nd.binary_closing(np.pad(m,8),iterations=6)[8:-8,8:-8,8:-8]
def zu(m):
    m=m.copy()
    for a in (0,1,2,0):
        w=np.moveaxis(m,a,0)
        for i in range(len(w)): w[i]=nd.binary_fill_holes(w[i])
    return m
m=zu(m)
# Brustkorb: Luft zwischen vorderer und hinterer Körperwand gehört immer dazu
m|=(np.maximum.accumulate(m,1)&np.maximum.accumulate(m[:,::-1],1)[:,::-1]&np.maximum.accumulate(m,2)&np.maximum.accumulate(m[:,:,::-1],2)[:,:,::-1])
m=nd.binary_dilation(m,iterations=2); P=np.argwhere(m); lo=P.min(0)*[kz,k,k]; hi=np.minimum((P.max(0)+1)*[kz,k,k],v.shape); lo[0]=0; hi[0]=v.shape[0]
ext=(hi-lo)*sp; N=np.floor(ext/mm).astype(int); mitte=(lo+hi-1)/2 # Mittelpunkt in Quellvoxeln
f=nd.gaussian_filter1d(v.astype(np.float32),max(.01,.42*mm/sp[0]*(mm/sp[0]>1.2)),axis=0,mode='nearest')
s=.36*mm/sp[1]*(mm/sp[1]>1.15)
if s>0: f=nd.gaussian_filter1d(nd.gaussian_filter1d(f,s,axis=1),s,axis=2)
A=np.diag(mm/sp); off=mitte-A@((N-1)/2); w=nd.affine_transform(f,A,off,output_shape=tuple(N),order=1,cval=-1000,mode='nearest'); mk=nd.affine_transform(m.astype(np.float32),A/[kz,k,k]*np.eye(3),off/[kz,k,k],output_shape=tuple(N),order=1)>.5
x=np.where(mk,np.clip(np.rint(w/4)*4,-1000,3000),-1000).astype(np.int32)//4*4
r3=lambda q:[round(float((q[2]-mitte[2])*sp[2]),1),round(float((q[1]-mitte[1])*sp[1]),1),round(float((q[0]-z0-mitte[0])*sp[0]),1)] # Quelle (z,y,x) -> Raum (x,y,z mm)
B=[]
for q in I['seg']:
    if 'datei' not in q or not(rest and any(q['name'].startswith(n) for n in rest[0].split(','))): continue
    M=np.unpackbits(np.load(q['datei']))[:int(np.prod(I['n']))].reshape(I['n']).astype(bool); p=np.argwhere(M); c=p.mean(0); d=nd.distance_transform_edt(M[p[:,0].min():p[:,0].max()+1,p[:,1].min():p[:,1].max()+1,p[:,2].min():p[:,2].max()+1],sampling=sp); i=np.array(np.unravel_index(np.argmax(d),d.shape))+p.min(0)
    B.append(dict(name=q['name'],mitte=r3(c),innen=r3(i),r_innen=round(float(d.max()),1),min=r3(p.min(0)),max=r3(p.max(0)),ml=round(float(len(p)*np.prod(sp)/1000),1)))
d=x//4; p=np.zeros_like(d); p[:,:,1:]=d[:,:,:-1]; u=np.zeros_like(d); u[:,1:]=d[:,:-1]; e=d-(p+u)//2; zz=((e<<1)^(e>>31)).astype(np.uint16); raw=(zz&255).astype(np.uint8).tobytes()+(zz>>8).astype(np.uint8).tobytes(); gz=gzip.compress(raw,9,mtime=0); open(f'{out}/{fall}.hu','wb').write(gz)
J=dict(n=[int(q) for q in N[::-1]],sp=[mm]*3,stufe=4,quelle=I['uid'],befunde=B); np.save(meta[:-5]+f'_pk_{fall}.npy',x.astype(np.int16)); json.dump(J,open(f'{out}/{fall}.json','w'),ensure_ascii=False); print(fall,J['n'],round(len(gz)/1e6,1),'MB',B,'Ursprung',r3(np.array([z0+mitte[0],mitte[1],mitte[2]])),flush=True)
