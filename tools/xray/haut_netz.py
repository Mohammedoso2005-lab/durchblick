# Handoberfläche, Schritt 2: Dichtefeld -> Netz mit Normalen, Gelenkgewichten, Eigenschatten. Aufruf: haut_netz.py feldordner ziel.netz
import sys,json,gzip,numpy as np
from scipy import ndimage as ni
from skimage.measure import marching_cubes
P,Z=sys.argv[1:3]; j=json.load(open(P+'/feld.json')); n=j['n']; D=j['D']; o=np.array(j['o'],float); f=np.fromfile(P+'/feld.bin',np.uint16).reshape(n[2],n[1],n[0]).astype(np.float32); b=np.fromfile(P+'/seg.bin',np.uint8).reshape(f.shape)
m=f>450; st=ni.generate_binary_structure(3,1); c=ni.binary_closing(np.pad(m,4),st,iterations=3)[4:-4,4:-4,4:-4]; c=ni.binary_fill_holes(c); lab,k=ni.label(c); c=lab==np.argmax(np.bincount(lab.ravel())[1:])+1
g=np.where(c,np.maximum(np.minimum(f,900),np.where(m,0,700)),np.minimum(f,440)); inn=ni.binary_erosion(c,st,iterations=2); g[inn]=900; g=ni.gaussian_filter(g,1.0); g[:, :3]=0
fein=ni.gaussian_filter(np.where(inn,900,np.minimum(f,900)),.75)
q=1.75; zg=[int(s/q) for s in f.shape]; co=np.meshgrid(*[np.arange(s)*q for s in zg],indexing='ij'); h=ni.map_coordinates(g,co,order=1); v,fa,_,_=marching_cubes(h,450.0); v=v*q
print('Punkte',len(v),'Dreiecke',len(fa)); assert len(v)<65536
gr=[ni.map_coordinates(ni.sobel(fein,a),v.T,order=1) for a in range(3)]; gg=[ni.map_coordinates(ni.sobel(g,a),v.T,order=1) for a in range(3)]; N=-(np.stack(gr,1)*.12+np.stack(gg,1)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
# Orientierung prüfen: Dreiecke sollen nach außen zeigen
fn=np.cross(v[fa[:,1]]-v[fa[:,0]],v[fa[:,2]]-v[fa[:,0]]); s=(fn*N[fa[:,0]]).sum(1).mean(); fa=fa if s*1>0 else fa[:,::-1]
# Achtung: Reihenfolge (z,y,x) ist eine Spiegelung von (x,y,z), deshalb Umlauf umkehren
fa=fa[:,::-1]
# Gewichte
seg=j['seg']; ix={s:i for i,s in enumerate(seg)}; eltern={**{f'pp{i}':'hand' for i in range(2,6)},**{f'mp{i}':f'pp{i}' for i in range(2,6)},**{f'dp{i}':f'mp{i}' for i in range(2,6)},'mc1':'hand','pp1':'mc1','dp1':'pp1'}; b2=b.copy(); b2[b2==ix['arm']]=ix['hand']; B=b2[::2,::2,::2]; near=ni.distance_transform_edt(B==255,return_distances=False,return_indices=True); own=B[tuple(near)]; vi=np.clip((v/2+.5).astype(int),0,np.array(B.shape)-1); ow=own[vi[:,0],vi[:,1],vi[:,2]]
I=np.zeros((len(v),2),np.uint8); W=np.ones(len(v),np.float32); I[:,0]=I[:,1]=ow; best=np.zeros(len(v),np.float32)
for s in seg:
    if s=='arm': continue
    nb=[eltern.get(s)]+[k for k,e in eltern.items() if e==s]; mk=B==ix[s]; d=ni.distance_transform_edt(~mk)*2*D; dv=ni.map_coordinates(d,(v/2).T,order=1)
    for u in nb:
        if u is None: continue
        r=16. if {s,u}=={'hand','mc1'} else 9. if 'hand' in (s,u) else 6.; t=np.clip(dv/r,0,1); w=.5*(1-t*t*(3-2*t)); q2=(ow==ix[u])&(w>best); best[q2]=w[q2]; I[q2,1]=ix[s]
W=1-best
# Gewichte entlang der Fläche glätten
import scipy.sparse as sp
e=np.concatenate([fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(v),)*2).tocsr(); A.data[:]=1; dg=np.asarray(A.sum(1)).ravel()
F=np.zeros((len(v),len(seg)),np.float32); F[np.arange(len(v)),I[:,0]]+=W; F[np.arange(len(v)),I[:,1]]+=1-W
for _ in range(5): F=(F+ (A@F)/dg[:,None])/2
od=np.argsort(-F,1)[:,:2]; I=od.astype(np.uint8); w0=np.take_along_axis(F,od,1); W=w0[:,0]/w0.sum(1)
# Normalen entlang der Fläche glätten (Schichtraster des CT)
for _ in range(3): N=(N+(A@N)/dg[:,None])/2; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
# Eigenschatten: wie viel Masse liegt um den Punkt
oc=ni.gaussian_filter(c.astype(np.float32),6/D); aus=v+N*4; ao=ni.map_coordinates(oc,aus.T,order=1); ao=1-np.clip((ao-.33)/.36,0,1)*.62; fl=ni.gaussian_filter(fein,3.2); f2=ni.gaussian_filter(fein,1.3); fur=ni.map_coordinates(fl-f2,(v+N*.4).T,order=1); fur=np.clip(fur/90,-1,1)
X=np.stack([o[0]+v[:,2]*D,o[1]+v[:,1]*D,o[2]+v[:,0]*D],1); NX=N[:,::-1]
nagel=np.zeros(len(v)); 
for k,d in j['dp'].items():
    a=np.array(d['a']); jn=np.array(d['j']); p=X-np.array(d['c']); t=p@a; mask=I[:,0]==ix[k]; tmax=np.percentile(t[mask],99.5); qn=np.array(d['n']); dor=np.cross(qn,a); dor/=np.linalg.norm(dor)
    if k!='dp1' and dor[2]<0: dor=-dor
    if k=='dp1' and dor[2]<0: dor=-dor
    qu=np.cross(a,dor); L=(13 if k=='dp1' else 11.5 if k!='dp5' else 9.5); br=(6.2 if k=='dp1' else 5.2 if k!='dp5' else 4.3); tt=(t-(tmax-1.6-L/2))/(L/2); uu=(p@qu)/br; r=np.abs(tt)**4+np.abs(uu)**4; nagel=np.maximum(nagel,mask*np.clip((1-r)*6,0,1)*np.clip(((NX@dor)-.35)*5,0,1)); print(k,'Nagelpunkte',int((nagel*mask>.5).sum()),dor.round(2))
out=b''.join([np.round((X+200)*128).astype('<u2').tobytes(),np.round(NX*127).astype(np.int8).tobytes(),I.tobytes(),np.round(W*255).astype(np.uint8).tobytes(),np.round(ao*255).astype(np.uint8).tobytes(),np.round(nagel*255).astype(np.uint8).tobytes(),np.round(fur*127+128).astype(np.uint8).tobytes(),b'\0'*0]); 
if len(out)%2: out+=b'\0'
out+=fa.astype('<u2').tobytes(); kopf=json.dumps({'n':len(v),'f':len(fa),'rest':j['rest'],'seg':seg}).encode(); kopf+=b' '*((-(len(kopf)+4))%4); open(Z,'wb').write(gzip.compress(len(kopf).to_bytes(4,'little')+kopf+out,9)); print('Datei',len(open(Z,'rb').read()))
