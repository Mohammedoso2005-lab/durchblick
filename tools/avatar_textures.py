# Rocketbox-TGA -> WebP; Kasack einfärben, Haare der Patientin ergrauen
import sys,os,numpy as np
from PIL import Image
A,O=sys.argv[1:3]
def lum(a): return a@np.array([.3,.59,.11])
def sat(a): return (a.max(-1)-a.min(-1))/np.maximum(a.max(-1),1)
def scrubs(im,col):
    a=np.asarray(im.convert('RGB')).astype(float)
    m=np.clip((0.16-sat(a))/0.06,0,1)*np.clip((lum(a)-60)/40,0,1)
    t=(lum(a)[...,None]/235)*np.array(col,float)
    return Image.fromarray(np.clip(a*(1-m[...,None])+t*m[...,None],0,255).astype(np.uint8))
def petrol(im,col): # grüner Kasack -> Petrol
    a=np.asarray(im.convert('RGB')).astype(float); m=np.clip((a[...,1]-a[...,0]*1.25-4)/14,0,1)[...,None]
    t=lum(a)[...,None]/92*np.array(col,float); return Image.fromarray(np.clip(a*(1-m)+t*m,0,255).astype(np.uint8))
def grey(im):
    a=np.asarray(im).astype(float); l=lum(a[...,:3])[...,None]
    g=np.clip(l*0.75+62,0,232)*np.array([1,.985,.96]); a[...,:3]=g
    return Image.fromarray(a.astype(np.uint8),im.mode)
def grey_hair_f009(im):
    from PIL import ImageFilter,ImageDraw
    a=np.asarray(im).astype(float); h,w=a.shape[:2]; l=lum(np.asarray(im.filter(ImageFilter.GaussianBlur(w/170))).astype(float))
    m=np.clip((112-l)/34,0,1); f=Image.new('L',(w,h),0); d=ImageDraw.Draw(f)
    d.ellipse([.335*w,.2*h,.67*w,.6*h],fill=255); d.rectangle([0,.6*h,.5*w,h],fill=255); d.ellipse([.19*w,.3*h,.31*w,.43*h],fill=255); d.ellipse([.72*w,.3*h,.8*w,.43*h],fill=255)
    m*=1-np.asarray(f.filter(ImageFilter.GaussianBlur(w/90))).astype(float)/255
    g=np.clip(lum(a)[...,None]*1.0+68,0,225)*np.array([1,.985,.965]); m=m[...,None]
    return Image.fromarray((a*(1-m)+g*m).astype(np.uint8))
L=[('Adults/Male_Adult_02','m003'),('Adults/Male_Adult_03','m004'),('Adults/Male_Adult_14','m012'),('Adults/Female_Adult_14','f017'),('Adults/Female_Adult_15','f018'),('Adults/Female_Adult_17','f006'),('Professions/Medical_Female_01','f152'),('Professions/Medical_Female_02','f153'),('Professions/Medical_Male_01','m152'),('Professions/Medical_Male_04','m162'),('Adults/Female_Adult_09','f009'),('Adults/Male_Adult_13','m010'),('Adults/Female_Adult_01','f001')]
for d,_ in L:
    T=f'{A}/Avatars/{d}/Textures'
    for f in sorted(os.listdir(T)):
        if len(sys.argv)>3 and _ not in sys.argv[3:]: continue
        if ' - wr' in f or 'wrinkle' in f or 'pecular' in f or 'protection' in f: continue
        im=Image.open(f'{T}/{f}'); n=f[:-4]; s=1024
        if 'opacity' in n or 'steto' in n or 'protec' in n: s=512
        if 'normal' in n and 'body' in n: s=1024
        if 'normal' in n and 'head' in n: s=512
        im=im.resize((s,s),Image.LANCZOS)
        if n=='m162_body_color': im=petrol(im,(50,112,128))
        if n=='f152_body_color': im=scrubs(im,(62,140,158))
        if n=='f009_opacity_color': im=grey(im)
        if n=='f009_head_color': im=grey_hair_f009(im)
        im.save(f'{O}/{n}.webp',quality=90 if 'normal' in n else 84,method=5); print(n,im.mode,s)
