import numpy as np,colorsys,json
from scipy import ndimage as ni
from skimage.segmentation import watershed
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor as E
from r import render
NAMES=['','radius','ulna','scaphoid','lunatum','triquetrum','pisiforme','trapezium','trapezoideum','capitatum','hamatum','mc1','mc2','mc3','mc4','mc5','pp1','dp1','pp2','mp2','dp2','pp3','mp3','dp3','pp4','mp4','dp4','pp5','mp5','dp5','sesam_r','sesam_u']
K={n:i for i,n in enumerate(NAMES)}
c0,di,ac,no=np.load('hand/frame.npy'); F=np.load('hand/rays.npy')
H=lambda x,y,t:c0+x*ac+y*di+t*no
R=lambda r,x,y:F[r-1][0]+x*F[r-1][1]+y*F[r-1][2]
S={ 'radius':[H(-12,-72,12),H(-12,-68,30),H(8,-76,22),H(30,-76,22),H(12,-110,22),H(12,-140,20)],'ulna':[H(52,-76,8),H(54,-76,16),H(56,-110,14)],
'scaphoid':[H(-3,-52,10),H(-3,-42,16),H(-3,-40,22),H(-6,-38,28),H(-9,-32,34),H(-11,-29,40)],
'lunatum':[H(15,-52,4),H(25,-57,10),H(28,-58,16),H(27,-55,22),H(25,-48,28),H(20,-48,34)],
'triquetrum':[H(42,-49,1),H(43,-48,4),H(48,-40,10),H(46,-37,16),H(40,-38,22),H(47,-36,17),H(53,-29,13),H(51,-31,17)],
'pisiforme':[H(56,-27,22),H(54,-24,28),H(55,-24,34)],
'trapezium':[H(-23,-9,28),H(-20,-11,34),H(-20,-11,40)],
'trapezoideum':[H(-17,-15,-2),H(-18,-16,4),H(-17,-14,10),H(-16,-13,16),H(-9,-10,22)],
'capitatum':[H(8,-13,-8),H(8,-14,-5),H(12,-28,1),H(15,-35,4),H(13,-35,10),H(10,-20,10),H(12,-10,13),H(10,-15,22)],
'hamatum':[H(35,-14,-8),H(35,-16,-3),H(35,-18,3),H(31,-20,10),H(38,-4,12),H(38,-3,16),H(36,0,22)],
'mc1':[H(-44,9,28),H(-38,11,34),H(-42,10,40),R(1,-60,6),R(1,-30,-6),R(1,0,-12),R(1,2,-5),R(1,2,-16)],
'mc2':[H(-26,3,-5),H(-25,5,3),H(-24,6,10),R(2,-60,-6),R(2,-40,-12),R(2,-10,-18),R(2,8,-16)],
'mc3':[H(2,10,-14),H(1,12,-8),H(1,10,-3),H(2,8,2),R(3,-85,16),R(3,-60,7),R(3,-50,5)],
'mc4':[H(25,12,-10),H(26,12,-5),R(4,-85,4),R(4,-55,0),R(4,-33,0)],
'mc5':[H(47,12,-3),H(47,10,3),R(5,-60,-1),R(5,-30,2),R(5,-3,1)],
'pp1':[R(1,17,-12),R(1,40,-3.5),R(1,60,-1),R(1,64,0)],'dp1':[R(1,75,4),R(1,90,13),R(1,107,21)],
'pp2':[R(2,27,-15),R(2,50,-18),R(2,80,-12),R(2,94,-8)],'mp2':[R(2,102,6),R(2,110,20),R(2,117,36)],'dp2':[R(2,125,50),R(2,130,62)],
'pp3':[R(3,-34,2),R(3,-10,-11),R(3,20,-21),R(3,40,-23)],'mp3':[R(3,53,-14),R(3,65,-5),R(3,80,11),R(3,86,18)],'dp3':[R(3,91,31),R(3,100,44),R(3,103,51)],
'pp4':[R(4,-20,-4),R(4,10,-16),R(4,40,-23),R(4,48,-23)],'mp4':[R(4,60,-13),R(4,75,2),R(4,85,15),R(4,89,20)],'dp4':[R(4,90,34),R(4,93,45),R(4,95,57)],
'pp5':[R(5,13,2),R(5,40,8),R(5,66,13)],'mp5':[R(5,79,3),R(5,88,-5),R(5,97,-17)],'dp5':[R(5,98,-31),R(5,99,-45),R(5,100,-53)]}
JO=set(['hamatum','capitatum'])
import heapq,numba as nb
@nb.njit
def dij(m,M,c):
    Z,Y,X=m.shape; T=np.full(m.shape,np.float32(1e9)); L=np.zeros(m.shape,np.uint8); h=[(np.float32(0),0,0,0)]; h.pop()
    for z in range(Z):
        for y in range(Y):
            for x in range(X):
                if M[z,y,x]>0 and m[z,y,x]: T[z,y,x]=0; L[z,y,x]=M[z,y,x]; heapq.heappush(h,(np.float32(0),z,y,x))
    while h:
        t,z,y,x=heapq.heappop(h)
        if t>T[z,y,x]: continue
        for a in range(-1,2):
            for b in range(-1,2):
                for d in range(-1,2):
                    s=a*a+b*b+d*d
                    if s==0: continue
                    i=z+a;j=y+b;k=x+d
                    if i<0 or j<0 or k<0 or i>=Z or j>=Y or k>=X or not m[i,j,k]: continue
                    n=np.float32(t+np.sqrt(s)*.5*(c[z,y,x]+c[i,j,k]))
                    if n<T[i,j,k]: T[i,j,k]=n; L[i,j,k]=L[z,y,x]; heapq.heappush(h,(n,i,j,k))
    return L
if __name__=='__main__':
    v=np.load('hand/iso.npy')[:400].astype(np.float32); m=np.load('hand/m2.npy'); sh=np.load('hand/sheet.npy'); L1=np.load('hand/L1.npy'); d=ni.distance_transform_edt(m)
    M=np.zeros(m.shape,np.int16)
    for n,P in S.items():
        for a,b in zip(P[:-1],P[1:]):
            for t in np.linspace(0,1,60):
                p=np.rint(a+(b-a)*t).astype(int)
                if m[tuple(p)]: M[tuple(p)]=K[n]
        for p in P:
            if not m[tuple(np.rint(p).astype(int))]: print('Saat ausserhalb',n,np.rint(p))
    M[(L1==30)&(d>1.5)]=K['sesam_u']; M[(L1==29)&(d>1.5)]=K['sesam_r']; 
    M[375:][m[375:]&(np.arange(m.shape[1])[None,:,None]<0)]=0
    cost=1+.22*np.clip(sh-14,0,60)
    zz=np.zeros(m.shape,bool)
    for q in ('sesam_u','sesam_r'): zz|=False
    L=dij(m,M,cost.astype(np.float32)); 
    for q in ('sesam_u','sesam_r'):
        far=(L==K[q])&(ni.distance_transform_edt(M!=K[q])>4.5); L[far]=0
    hol=m&(L==0); M2=L.astype(np.int16); 
    for q in ('sesam_u','sesam_r'): M2[M2==K[q]]=0
    L3=dij(m,M2,np.ones(m.shape,np.float32)); L[hol]=L3[hol]
    np.save('hand/L.npy',L)
    for i,n in enumerate(NAMES):
        if i: q=L==i; print(n,int(q.sum()),end='; ')
    rng=np.random.default_rng(11); cols=np.array([[0,0,0]]+[colorsys.hsv_to_rgb((i*.618)%1,.45+.4*(i%3)/2,1) for i in range(40)]); np.save('hand/cols.npy',cols)
    from skimage.measure import label as lb
    w=np.where(L>0,1000,-1000).astype(np.float32); C=[175,100,140]
    def one(a):
        r=np.deg2rad(a); Q=[ac*np.cos(r)+no*np.sin(r),di,-ac*np.sin(r)+no*np.cos(r)]
        if np.linalg.det(np.array([q[::-1] for q in Q]))<0: Q[0]=-Q[0]
        im,_=render(w,L,Q,760,.48,C,0,cols); return im
    with E(4) as ex: ims=list(ex.map(one,(0,180,70,250)))
    Image.fromarray(np.vstack([np.hstack(ims[:2]),np.hstack(ims[2:])])).save('shots/hg.png')
    # Schnitte mit Labels
    X,Y=np.meshgrid(np.arange(-60,70,1/4),np.arange(-80,40,1/4)); o=[]
    for t in (-11,-5,1,7,13,19,25,31):
        P=[c0[k]+X*ac[k]+Y*di[k]+t*no[k] for k in range(3)]; g=np.clip((ni.map_coordinates(v,P,order=1,cval=-1000)+150)/1000,0,1); l=ni.map_coordinates(L,P,order=0)
        ed=(l!=np.roll(l,1,0))|(l!=np.roll(l,1,1)); im=np.repeat(g[...,None],3,2); im[ed]=cols[np.maximum(l,np.maximum(np.roll(l,1,0),np.roll(l,1,1)))][ed]; o.append((im*255).astype(np.uint8))
    Image.fromarray(np.vstack([np.hstack(o[:4]),np.hstack(o[4:])])).save('shots/hg2.png')
