import numpy as np
from scipy import ndimage as ni
v=np.load('ct/hF_r.npy')[10:,200:620].astype(np.float32); u=ni.zoom(v,(1/.488281,1,1),order=1); np.save('hand/iso2.npy',u.astype(np.int16)); print(u.shape)
