# Kachelbare Oberflächentexturen (keine medizinischen Bilder)
import numpy as np,sys
from PIL import Image
from scipy import ndimage as ni
O=sys.argv[1]; R=np.random.default_rng(5); N=512
g=lambda s,a=None: ni.gaussian_filter(R.standard_normal((N,N)),s,mode='wrap')
n=lambda x:(x-x.mean())/x.std()
def save(a,f,q=88): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{O}/{f}.webp',quality=q,method=6)
# Vinylboden: feine Sprenkel zweier Größen, um 235 (wird mit Grundfarbe multipliziert)
b=236+3.5*n(g(24))+2.5*n(g(1)); c=np.stack([b]*3,-1)
for s,t,d in ((1.6,2.0,-26),(1.3,2.25,16),(2.4,2.3,-15)):
    m=np.clip((n(g(s))-t)*3,0,1)[...,None]; c+=m*np.array([d,d*.9,d*.8])
save(c,'boden')
def nrm(h,k,f):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); save(np.stack([-dx/l,dy/l,1/l],-1)*127.5+127.5,f,92)
nrm(n(g(3))+.5*n(g(1.4)),.35,'wand_n')
# Holzdekor Buche: gestreckte Maserung
y,x=np.mgrid[0:N,0:N]/N
w=n(ni.gaussian_filter(R.standard_normal((N,N)),(60,2.2),mode='wrap')); w2=n(ni.gaussian_filter(R.standard_normal((N,N)),(14,.7),mode='wrap')); w3=n(ni.gaussian_filter(R.standard_normal((N,N)),(120,14),mode='wrap'))
h=np.array([228,220,208])[None,None]+(w*7+w2*4+w3*8)[...,None]*np.array([1,1.15,1.35]); p=np.clip((n(ni.gaussian_filter(R.standard_normal((N,N)),(7,.6),mode='wrap'))-2.1)*2,0,1); save(h-p[...,None]*34,'holz')
# Mineralfaserdecke: 1 Kachel = 0,625 m Platte mit Schiene
c=np.full((N,N),240.)+2*n(g(1)); c-=np.clip((n(g(1.5))-1.7)*3,0,1)*30
e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))*625; c=np.where(e<12,246,c); c=np.where((e>=12)&(e<16),188,c); c=np.where(e<1.2,205,c); save(np.stack([c]*3,-1),'decke')
# Stoff
s=228+10*np.sin(x*2*np.pi*64)*np.sin(y*2*np.pi*64)+7*n(g(.8)); save(np.stack([s]*3,-1),'stoff')
