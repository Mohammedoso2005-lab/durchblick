# Hand/Unterarm ausschneiden: Bereiche aus Uebersicht; Ausgabe npy int16 (z,y,x) aufsteigend z=kopfwaerts
import sys,glob,numpy as np,pydicom
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image
d,z0,z1,x0,x1,name=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
fs=glob.glob(f'ct/vh_{d}/**/*.dcm',recursive=True)
H=sorted(P(4).map(lambda f:(float(pydicom.dcmread(f,stop_before_pixels=True,specific_tags=['ImagePositionPatient']).ImagePositionPatient[2]),f),fs))
v=np.stack(list(P(3).map(lambda i:(pydicom.dcmread(H[i][1]).pixel_array[:,x0:x1].astype(np.int32)-1024).astype(np.int16),range(z0,z1))))
np.save(f'ct/{name}.npy',v); w=lambda a,l=-100,h=1300:(np.clip((a-l)/(h-l),0,1)*255).astype(np.uint8)
s=.488 if d=='F' else .527
A=w(v[::-1].max(1)); B=w(v[::-1].max(2)); im=np.hstack([A,B]); Image.fromarray(im).resize((int(im.shape[1]*s*2),im.shape[0]*2)).save(f'shots/{name}.png'); print(name,v.shape,(v>250).any((0,2)).nonzero()[0][[0,-1]])
