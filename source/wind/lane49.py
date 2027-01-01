import ctypes as ct
import numpy as np,cv2
cv2.setNumThreads(1)
from pathlib import Path
import os,sys,time
here=Path(__file__).resolve().parent
C=Path(os.environ['C'])
lib=None
class Map(ct.Structure):
 _fields_=[('tex',ct.c_void_p),('w',ct.c_int),('h',ct.c_int)]
def setup():
 global lib,ar,geometry,sky,cams,alpha
 if lib is not None:return
 t=time.monotonic()
 if __package__:from .subset import background
 else:from subset import background
 ar=background(version=49)
 geometry=np.load(here/'rev49/foreground.npy',mmap_mode='r',allow_pickle=False)
 assert ar.dtype=='f4' and geometry.dtype=='f4' and ar.shape[1:]==geometry.shape[1:]==(3,9)
 assert ar.flags.c_contiguous and geometry.flags.c_contiguous
 sky=np.ascontiguousarray(np.load(here.parent/'b42/sun.npy')[:,:3],np.float32)
 with np.load(C/'kit42/camera42.npz') as z:
  cams=np.ascontiguousarray(np.column_stack([z[k] for k in ('pos','right','up','front')]+[1920/np.tan(np.deg2rad(z['hfov']*.5))]),np.float32)
 alpha=[cv2.imread(str(C/'flight25'/f'{x}.png'),-1)[:,:,3].copy() for x in ['foliage','leafclose','sakura']]
 assert sky.shape==(7806,3) and cams.shape==(7806,13) and all(t.dtype==np.uint8 for t in alpha)
 dll=ct.CDLL(str(here/'rev49/sight48.so'));v=ct.c_void_p
 dll.initH.argtypes=[v,ct.c_int,v,ct.c_int,v,v,v];dll.initH.restype=None
 dll.drawH.argtypes=[ct.c_int,v,ct.c_int];dll.drawH.restype=ct.c_int
 dll.initH(ar.ctypes.data,len(ar),geometry.ctypes.data,len(geometry),sky.ctypes.data,cams.ctypes.data,(Map*3)(*[Map(x.ctypes.data,*x.shape[::-1]) for x in alpha]))
 lib=dll
 print('scene',len(ar),len(geometry),time.monotonic()-t,flush=True)
def apply(k,buf,sam=2):
 if k<5410 or k>5878:return 0
 if int(k)!=k or not (1<=sam<=4) or buf.dtype!=np.uint8 or buf.shape!=(3240,3840) or not buf.flags.c_contiguous or not buf.flags.writeable:raise ValueError("expected UHD YUV420p uint8 buffer and 1-4 samples")
 if not lib:setup()
 return lib.drawH(k,buf.ctypes.data,sam)
