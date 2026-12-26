import numpy as np,sys
from PIL import Image
from scipy import ndimage as ni
src,dst=sys.argv[1:3]; SC=2.0
for z in (sys.argv[3:] or ('flur','ct','schalt')):
    a=np.load(f'{src}/lm_{z}.npy').astype(np.float32); m=(a.sum(-1)>0)
    # Rauschen dämpfen: kantenerhaltend (gemeinsamer Bilateralfilter über Verschiebungen)
    l=np.sqrt(np.clip(a,0,4)); s=np.zeros_like(l); w=np.zeros(l.shape[:2],np.float32); g=ni.uniform_filter(l.mean(-1)*m,5)/np.maximum(ni.uniform_filter(m.astype(np.float32),5),1e-3)
    for dy in range(-4,5):
        for dx in range(-4,5):
            q=np.roll(l,(dy,dx),(0,1)); mq=np.roll(m,(dy,dx),(0,1)); gg=np.roll(g,(dy,dx),(0,1)); k=np.exp(-(dx*dx+dy*dy)/9-((gg-g)/.035)**2)*mq; s+=q*k[...,None]; w+=k
    l=np.where(m[...,None],s/np.maximum(w,1e-4)[...,None],0)**2
    # Leere und durch Nachbarbauteile verdeckte (schwarze) Texel mit dem nächsten gültigen Wert füllen,
    # damit Mipmaps und Filterung an Inselrändern keine schwarzen Nähte erzeugen
    ok=m&(l.mean(-1)>.035); ok=ni.binary_opening(ok,iterations=1)
    ix=ni.distance_transform_edt(~ok,return_distances=False,return_indices=True); l=l[ix[0],ix[1]]
    x=np.clip(l/SC,0,1); x=np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
    Image.fromarray((x*255+.5).astype(np.uint8)).save(f'{dst}/lm_{z}.webp',quality=90,method=5); print(z,np.percentile(l[m],[5,50,95]))
