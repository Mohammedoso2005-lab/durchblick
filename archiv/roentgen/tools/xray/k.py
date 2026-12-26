import numpy as np
from scipy import ndimage as ni
from PIL import Image
import importlib.util,sys
sys.path.insert(0,'hand'); from g import dij,NAMES,K
v=np.load('hand/iso2.npy').astype(np.float32); L=np.zeros(v.shape,np.uint8); L[:400,:270]=np.load('hand/L.npy')
sm=ni.gaussian_filter(v,.6); b=sm>170
l,n=ni.label(b); wire=np.zeros(b.shape,bool)
# Kabel: duenne Komponente
cnt=np.bincount(l.ravel()); hb=set(np.unique(l[L>0])); other=np.isin(l,[i for i in range(1,n+1) if i not in hb and cnt[i]>20]); 
objs=ni.find_objects(l); w=[i for i in range(1,n+1) if i not in hb and cnt[i]>200]; print([(i,cnt[i],objs[i-1]) for i in w][:12])
up=b.copy(); up[:399]=False; f=up.copy()
for z in range(399,v.shape[0]): f[z]=ni.binary_fill_holes(ni.binary_closing(up[z],iterations=1))
mm=f; M=np.zeros(v.shape,np.int16); M[399]=L[399]; M[399][~mm[399]]=0
U=dij(mm,M,np.ones(v.shape,np.float32)); L[400:]=U[400:]
print('ohne Zuordnung oben',int((f[400:]&(L[400:]==0)).sum()))
soft=ni.gaussian_filter(v,.7)>-350; dt=ni.distance_transform_edt(soft)
pel=np.isin(l,[i for i in w if cnt[i]>50000]); 
M=np.zeros(v.shape,np.int16); M[L>0]=1; M[(dt>55)&(ni.distance_transform_edt(L==0)>45)]=2; M[pel]=2
wires=np.isin(l,[i for i in w if cnt[i]<20000]); wires=ni.binary_dilation(wires,iterations=3); M[wires]=3
c=(1+60/np.maximum(dt,1)**1.5).astype(np.float32); ZT=318; hand=np.zeros(v.shape,bool); hand[:ZT,:300]=dij((soft|wires)[:ZT,:300].copy(),M[:ZT,:300].copy(),c[:ZT,:300].copy())==1
TAB={302:[(166,157),(158,175),(150,200),(143,218),(133,238),(108,262)],320:[(160,165),(157,185),(150,205),(147,225),(138,245),(110,273)],345:[(155,170),(152,190),(146,215),(140,240),(128,262),(112,290)],380:[(150,190),(148,215),(142,245),(135,275),(125,300),(113,318)],430:[(143,222),(143,245),(142,270),(138,300),(133,320),(130,335)],500:[(147,300),(148,310),(149,320),(149,330),(149,340),(147,355)],532:[(147,310),(148,320),(149,330),(149,340),(149,350),(147,365)]}
zk=np.array(sorted(TAB)); TK=np.array([TAB[z] for z in zk],float); yy,xx=np.mgrid[0:v.shape[1],0:v.shape[2]]
for z in range(302,v.shape[0]):
    q=np.array([[np.interp(z,zk,TK[:,i,k]) for k in (0,1)] for i in range(6)]); lim_=np.interp(np.arange(v.shape[1]),q[:,1],q[:,0]); yu=np.interp(z,[302,320,345,380,430,500,532],[263,278,299,330,368,406,414]); m=soft[z]&~wires[z]&(xx<lim_[:,None])&(yy<yu)&(xx<q[5][0]+18-np.maximum(0,(yy-q[5][1])/max(6,yu-q[5][1]))*40); l_,n_=ni.label(m); m=np.isin(l_,np.unique(l_[L[z]>0])[1:] if (l_[L[z]>0]==0).any() else np.unique(l_[L[z]>0])); m=ni.binary_opening(m,iterations=4)|(L[z]>0); hand[z]=ni.binary_fill_holes(m)
sd=lambda m:ni.distance_transform_edt(m)-ni.distance_transform_edt(~m)
A_,B_=sd(ni.binary_closing(hand[284],iterations=6)),sd(hand[303])
for z in range(285,303): t=(z-284)/19; hand[z]=((A_*(1-t)+B_*t)>0)&soft[z]|(L[z]>0)
for n_,R in [(x,15 if x[:2]=='dp' else 19 if x[:2]=='mp' else 25) for x in NAMES if x[:2] in ('dp','mp','pp')]:
    pass
d,ii=ni.distance_transform_edt(L==0,return_indices=True); nl=L[ii[0],ii[1],ii[2]]; Rm=np.array([99]+[99]*31); 
for k_,x in enumerate(NAMES):
    if x[:2]=='dp': Rm[k_]=21 if x=='dp1' else 15
    if x[:2]=='mp': Rm[k_]=19
    if x[:2]=='pp': Rm[k_]=26
hand&=d<=Rm[nl]
import json
jj=json.load(open('hand/j.json')); lim={'dp2':17,'dp3':16.5,'dp4':15.5,'dp5':13.5,'mp2':20,'mp3':18.5,'mp4':17.5,'mp5':16.5}
for x,li in lim.items():
    q=np.argwhere(hand&(nl==K[x])); r=np.abs((q-np.array(jj['cen'][x]))@np.array(jj['J'][x]['n'])); o_=q[r>li]; hand[o_[:,0],o_[:,1],o_[:,2]]=False
for x,li in {'pp2':20,'pp3':20,'pp4':19,'pp5':17}.items():
    q=np.argwhere(hand&(nl==K[x])); r=np.abs((q-np.array(jj['cen'][x]))@np.array(jj['J'][x]['n'])); t=np.linalg.norm(q-np.array(jj['J'][x]['c']),axis=1); o_=q[(r>li)&(t>38)]; hand[o_[:,0],o_[:,1],o_[:,2]]=False
lab,n=ni.label(ni.binary_erosion(hand,iterations=2)|(L>0)); core=lab==np.argmax(np.bincount(lab[L>0])); hand&=ni.binary_dilation(core,iterations=3)
lab,n=ni.label(hand); hand=lab==np.argmax(np.bincount(lab[L>0]))
hand=(ni.gaussian_filter(hand.astype(np.float32),1.4)>.5)&soft|(L>0)
np.save('hand/L2.npy',L); np.save('hand/soft.npy',hand); print(hand.sum())
o=[]
for z in (30,50,70,90,110,130,200,310,325,360,430,500): 
    g=np.clip((v[z]+200)/900,0,1); im=np.repeat(g[...,None],3,2); e=hand[z]^ni.binary_erosion(hand[z]); im[e]=[1,.8,0]; im[M[z]==2]=[0,0,1]; o.append((im*255).astype(np.uint8))
Image.fromarray(np.vstack([np.hstack(o[i:i+4]) for i in (0,4,8)])).save('shots/hk.png')
