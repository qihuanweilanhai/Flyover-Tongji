"""Camera-aligned physical facade replacement of the Tongji humanities wing."""
from pathlib import Path
import ctypes as ct, numpy as np, os
here=Path(__file__).resolve().parent
grid=Path(os.environ['B42'])
C=Path(os.environ['C'])
lib=None
class Map(ct.Structure):
 _fields_=[('tex',ct.c_void_p),('w',ct.c_int),('h',ct.c_int)]
def setup():
 global lib,ar,geometry,sky,cams,alpha
 if lib is not None:return
 import cv2
 world=np.load(grid/'world.npy','r')
 ar=world[np.load(here/'extended.npy')]
 geometry=np.load(here/'facade.npy')
 sky=np.ascontiguousarray(np.load(grid/'sun.npy')[:,:3],np.float32)
 with np.load(C/'kit42/camera42.npz') as z:
  cams=np.ascontiguousarray(np.column_stack([z[k] for k in ('pos','right','up','front')]+[1920/np.tan(np.deg2rad(z['hfov']*.5))]),np.float32)
 alpha=[cv2.imread(str(C/'flight25'/f'{x}.png'),-1)[:,:,3].copy() for x in ['foliage','leafclose','sakura']]
 dll=ct.CDLL(str(here/'courtyard.so'))
 v=ct.c_void_p
 dll.initH.argtypes=[v,ct.c_int,v,ct.c_int,v,v,v];dll.initH.restype=None
 dll.drawH.argtypes=[ct.c_int,v];dll.drawH.restype=None
 dll.initH(ar.ctypes.data,len(ar),geometry.ctypes.data,len(geometry),sky.ctypes.data,cams.ctypes.data,(Map*3)(*[Map(x.ctypes.data,*x.shape[::-1]) for x in alpha]))
 lib=dll
def apply(k,yuv):
 if k<=4950 or k>=5280:return
 assert yuv.flags.c_contiguous and yuv.flags.writeable and yuv.size==3840*3240 and yuv.dtype==np.uint8
 if lib is None:setup()
 lib.drawH(k,yuv.ctypes.data)
