import sys,glob,numpy as np,pydicom
from numpy.lib.format import open_memmap
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image
d=sys.argv[1]; fs=glob.glob(f'ct/vh_{d}/**/*.dcm',recursive=True)
def h(f): s=pydicom.dcmread(f,stop_before_pixels=True); return float(s.ImagePositionPatient[2]),f,s
H=sorted(P(4).map(h,fs),key=lambda t:t[0]); s=H[0][2]; print(d,len(H),s.Rows,s.Columns,s.PixelSpacing,s.ImageOrientationPatient,s.RescaleIntercept,s.RescaleSlope,s.get('LicenseURL'),'dz',np.unique(np.round(np.diff([t[0] for t in H]),2)),s.get('ConvolutionKernel'),s.get('PatientPosition'))
n=len(H); k=2; mip=np.zeros((n,s.Columns//k),np.float32); mean=mip.copy()
def g(i): a=pydicom.dcmread(H[i][1]); v=a.pixel_array*float(a.RescaleSlope)+float(a.RescaleIntercept); mip[i]=v.max(0)[:s.Columns//k*k:k]; mean[i]=np.maximum(v+1000,0).sum(0)[:s.Columns//k*k:k]
for i in range(0,n,64): list(P(3).map(g,range(i,min(n,i+64))))
np.save(f'ct/vh_{d}_ov.npy',np.stack([mip,mean]))
w=lambda a,l,h:(np.clip((a-l)/(h-l),0,1)*255).astype(np.uint8)
Image.fromarray(np.hstack([w(mip[::-1],0,1500),w(mean[::-1],0,mean.max()*.8)])).resize((1000,int(1000*n/(2*s.Columns*float(s.PixelSpacing[0]))))).save(f'shots/vh_{d}.png')
