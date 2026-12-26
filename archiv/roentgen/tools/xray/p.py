# Packt das Gelenkmodell der Hand: je Segment Kasten mit w*(HU+1000), Knochenlabel, Hautnetz mit Gewichten
import numpy as np,json,gzip,sys
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
sys.path.insert(0,'hand'); from g import NAMES,K,dij
out='/home/user/durchblick/assets/xray/'; mm=.488281
v=np.load('hand/iso2.npy').astype(np.float32); L=np.load('hand/L2.npy'); H=np.load('hand/soft.npy')|(L>0); H=ni.binary_closing(H,iterations=2)
SEG=['arm','hand','mc1','pp1','dp1']+[f'{a}{i}' for i in (2,3,4,5) for a in ('pp','mp','dp')]
par={'hand':'arm','mc1':'hand','pp1':'mc1','dp1':'pp1'}; 
for i in (2,3,4,5): par[f'pp{i}']='hand';par[f'mp{i}']=f'pp{i}';par[f'dp{i}']=f'mp{i}'
sg=lambda n:'arm' if n in('radius','ulna') else 'mc1' if n.startswith('sesam') else n if n in SEG else 'hand'
b2s=np.array([-1]+[SEG.index(sg(n)) for n in NAMES[1:]])
S=np.where(L>0,b2s[L],-1).astype(np.int8)
bb=ni.find_objects(H.astype(int))[0]; bb=tuple(slice(max(0,s.start-4),min(n,s.stop+4)) for s,n in zip(bb,v.shape)); print(bb)
v,L,H,S=v[bb],L[bb],H[bb],S[bb]; org=np.array([s.start for s in bb],float)
nS=len(SEG); near=np.full(v.shape,1e9,np.float32); arg=np.zeros(v.shape,np.int8); D=[]
for i in range(nS):
    q=ni.find_objects((S==i).astype(int))[0]; d=np.full(v.shape,200.,np.float32); w=tuple(slice(max(0,s.start-60),min(n,s.stop+60)) for s,n in zip(q,v.shape)); d[w]=ni.distance_transform_edt(S[w]!=i); D.append(d); m=d<near; near[m]=d[m]; arg[m]=i
dt=ni.distance_transform_edt(H); c=(1+40/np.maximum(dt,1)**1.4).astype(np.float32); G=dij(H,(S+1).astype(np.int16),c).astype(np.int8)-1
arg=np.where(G>=0,G,arg).astype(np.int8); near=np.choose(np.zeros(1,int),[near]); 
for i in range(nS): m=arg==i; near[m]=D[i][m]
h=6.; W=[np.zeros(v.shape,np.float32) for _ in range(nS)]
nb={i:[j for j in range(nS) if par.get(SEG[j])==SEG[i] or par.get(SEG[i])==SEG[j]] for i in range(nS)}
for i in range(nS):
    for j in nb[i]: pass
tot=np.zeros(v.shape,np.float32)
for i in range(nS):
    ok=(arg==i)|np.isin(arg,nb[i]); x=np.clip((near-D[i])/(2*h)+.5,0,1)*ok; x[arg==i]=np.maximum(x[arg==i],.5); W[i]=x; tot+=x
for i in range(nS): W[i]/=np.maximum(tot,1e-6); W[i][S>=0]=(S[S>=0]==i)
def enc(d):
    d=d.astype(np.int32); p=np.zeros_like(d);p[:,:,1:]=d[:,:,:-1]; u=np.zeros_like(d);u[:,1:]=d[:,:-1]; e=d-(p+u)//2; z=((e<<1)^(e>>31)).astype(np.uint16); return (z&255).astype(np.uint8).tobytes()+(z>>8).astype(np.uint8).tobytes()
raw=[];meta=[];off=0
zz=np.arange(v.shape[0])[:,None,None]+org[0]; v=np.where((L==0)&(zz>395),np.minimum(v,75),v); v=np.where((L==0)&(ni.distance_transform_edt(L==0)>4),np.minimum(v,130),v) # Randartefakt des Messfelds und Katheter kappen, Knochen bleibt
val=np.where(H,np.clip(v+1000,0,4000),0)
for i,n in enumerate(SEG):
    a=val*W[i]; a=np.where((L==0),np.rint(a/8)*8,np.rint(a/2)*2); q=ni.find_objects((a>30).astype(int))[0]; q=tuple(slice(max(0,s.start-1),min(k,s.stop+1)) for s,k in zip(q,v.shape))
    lb=np.where(S==i,L,0)[q].astype(np.uint8); r=enc(a[q])+lb.tobytes(); sh=[s.stop-s.start for s in q]; raw.append(r); meta.append(dict(n=n,p=par.get(n),o=[float(s.start+o) for s,o in zip(q,org)],s=sh)); print(n,sh,end=' ')
g=gzip.compress(b''.join(raw),9,mtime=0); open(out+'hand.vol','wb').write(g); print('\nvol MB',len(g)/1e6)
# Haut
f=3.3; sk=ni.gaussian_filter(H.astype(np.float32),1.6); sk2=ni.zoom(sk,1/f,order=1); ve,fa,no,_=marching_cubes(np.pad(sk2,1),.5); ve=(ve-1)*np.array([(a-1)/(b-1) for a,b in zip(sk.shape,sk2.shape)])
from skimage.measure import label as lbl
P=np.stack([ni.map_coordinates(W[i],ve.T,order=1) for i in range(nS)],1); ix=np.argsort(-P,1)[:,:3]; wt=np.take_along_axis(P,ix,1); wt/=np.maximum(wt.sum(1,keepdims=True),1e-6); ve=ve+org
print('Haut',len(ve),len(fa))
buf=np.rint(ve*32).astype(np.uint16).tobytes()+ix.astype(np.uint8).tobytes()+np.rint(wt*255).astype(np.uint8).tobytes()+fa.astype(np.uint16).tobytes()
open(out+'hand.haut','wb').write(gzip.compress(buf,9,mtime=0))
j=json.load(open('hand/j.json')); fr=np.load('hand/frame.npy')
r=lambda x:json.loads(json.dumps(x),parse_float=lambda s:round(float(s),4))
json.dump(r(dict(mm=mm,seg=meta,bones=NAMES,haut=[len(ve),len(fa)],frame=dict(c=fr[0].tolist(),di=fr[1].tolist(),ac=fr[2].tolist(),no=fr[3].tolist()),J=j['J'],ax=j['ax'],cen=j['cen'])),open(out+'hand.json','w'),separators=(',',':'))
