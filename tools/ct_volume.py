# TCIA CPTAC-CM C3L-06715 -> ausgerichtetes HU-Volumen, 0,5 x 0,5 x 1,0 mm, int16, verlustfrei komprimiert
# Schritte: Drehung in die Symmetrieebene (real aufgenommen: 10 Grad gekippt), Mittelung auf 1 mm, Luft ausserhalb des Kopfes = -1000 HU
import numpy as np,sys,json,zlib,gzip
from scipy import ndimage as ni
src,al,out=sys.argv[1:4]
roll,yaw,sx=np.load(al); r=np.deg2rad(roll);y=np.deg2rad(yaw)
Ry=np.array([[np.cos(r),0,np.sin(r)],[0,1,0],[-np.sin(r),0,np.cos(r)]]); Rz=np.array([[1,0,0],[0,np.cos(y),-np.sin(y)],[0,np.sin(y),np.cos(y)]])
M=Rz@Ry; sp=np.array([.3,.473,.473])
c0=np.array([75,121,121])/2*2.0; c0m=c0+np.array([200*.3,0,0]) # mm im Originalvolumen
c=c0m+np.array([0,0,sx*2])
v=np.load(f'{src}/b_soft.npy',mmap_mode='r'); b=np.load(f'{src}/b_bone.npy',mmap_mode='r')
NZ,NY,NX=176,396,344
o0=c0m-np.array([88+8,0,NX*.25]); 
def res(vol):
    acc=np.zeros((NZ,NY,NX),np.float32)
    v32=np.clip(np.asarray(vol),-1024,3071).astype(np.float32)
    ystart=43.0
    for dz in (-1/3,0,1/3):
        org=np.array([o0[0]+dz,ystart,o0[2]]) # mm out origin
        D=np.diag([1.0,.5,.5]); A=np.diag(1/sp)@M@D; off=(M@(org-c0m)+c)/sp
        acc+=ni.affine_transform(v32,A,off,output_shape=acc.shape,order=1,cval=-1000)
    return acc/3
a=res(v)
m=ni.gaussian_filter(a,1)>-350; m=ni.binary_opening(m,iterations=2); l,n=ni.label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1
m=ni.binary_closing(m,iterations=3); 
for i in range(NZ): m[i]=ni.binary_fill_holes(m[i])
m=ni.binary_dilation(m,iterations=4)
bb=res(b)
def enc(x,name):
    x=np.where(m,np.rint(x),-1000).astype(np.int16); np.save(f'{src}/{name}.npy',x)
    d=x.astype(np.int32); p=np.zeros_like(d); p[:,:,1:]=d[:,:,:-1]; u=np.zeros_like(d);u[:,1:,:]=d[:,:-1,:]; 
    pr=(p+u)//2; e=(d-pr).astype(np.int32); z=((e<<1)^(e>>31)).astype(np.uint16)
    raw=(z&255).astype(np.uint8).tobytes()+(z>>8).astype(np.uint8).tobytes()
    g=gzip.compress(raw,9,mtime=0); open(f'{out}/{name}.hu','wb').write(g); print(name,x.shape,len(g)/1e6)
enc(a,'kopf_weichteil'); enc(bb,'kopf_knochen')
json.dump({'shape':[NZ,NY,NX],'spacing':[1.0,.5,.5],'air':-1000},open(f'{out}/kopf.json','w'))
