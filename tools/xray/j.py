import numpy as np,json
from scipy import ndimage as ni
import g
from g import NAMES,K,F
L=np.load('hand/L.npy'); mm=.488281
c0,di,ac,no=np.load('hand/frame.npy')
ax={}; cen={}
for n in NAMES[1:]:
    q=np.argwhere(L==K[n]).astype(float); c=q.mean(0); cen[n]=c; u,s,V=np.linalg.svd(q[::5]-c,full_matrices=False); ax[n]=V[0]
chains=[['mc1','pp1','dp1']]+[[f'mc{i}',f'pp{i}',f'mp{i}',f'dp{i}'] for i in (2,3,4,5)]
for ch in chains:
    for i,n in enumerate(ch):
        ref=(cen[ch[i+1]]-cen[n]) if i+1<len(ch) else cen[n]-cen[ch[i-1]]
        if ax[n]@ref<0: ax[n]=-ax[n]
J={}
def joint(p,d,r=None):
    a=L==K[p]; b=L==K[d]; near=ni.distance_transform_edt(~a)<3.2; q=np.argwhere(near&b).mean(0); w=np.argwhere(ni.distance_transform_edt(~b)<3.2)  # Kontakt
    k=np.argwhere(a&(ni.distance_transform_edt(~b)<4)).mean(0); con=(q+k)/2
    # Kopfdicke: Knochenvoxel des proximalen Knochens in Scheibe 4..8 vor Kontakt
    v=np.argwhere(a); t=(v-con)@ax[p]; s=v[(t>-9)&(t<-3)]; return con,s
Rn={i+1:F[i][3] for i in range(5)}
ang=lambda a,b,n:np.degrees(np.arctan2(np.cross(a,b)@n,a@b))
for i,ch in enumerate(chains):
    n=Rn[i+1]
    if np.cross(ax[ch[0]],ax[ch[-1]])@n<0: n=-n   # positive Winkel = Beugung
    for p,d in zip(ch[:-1],ch[1:]):
        con,s=joint(p,d); up=np.cross(n,ax[p]); th=(s@up).max()-(s@up).min(); r=th/2; ce=con-ax[p]*r; ce+=up*(((s@up).max()+(s@up).min())/2-ce@up)*.8
        J[d]=dict(c=ce.tolist(),n=n.tolist(),flex=float(ang(ax[p],ax[d],n)),dev=float(np.degrees(np.arcsin(np.clip(ax[d]@n,-1,1))-np.arcsin(np.clip(ax[p]@n,-1,1)))),r=float(r*mm)); print(p,d,'Beugung %.0f Abw %.0f Kopfradius %.1f mm'%(J[d]['flex'],J[d]['dev'],r*mm))
con,_=joint('trapezium','mc1'); J['mc1']=dict(c=con.tolist())
con,_=joint('radius','lunatum'); con2,_=joint('radius','scaphoid'); J['hand']=dict(c=((con+con2)/2+di*12).tolist())
json.dump(dict(J=J,ax={k:v.tolist() for k,v in ax.items()},cen={k:v.tolist() for k,v in cen.items()}),open('hand/j.json','w'))
for n in ('mc1','mc2','mc3','mc4','mc5','radius'): print(n,'zur Handachse',[round(float(np.degrees(np.arcsin(ax[n]@w))),0) for w in (ac,no)],'Laenge mm',round(float(np.ptp(np.argwhere(L==K[n])@ax[n])*mm),1))
