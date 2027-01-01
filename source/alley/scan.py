import os,sys,numpy as np,ctypes as ct,cv2
from pathlib import Path
A=Path(__file__).resolve().parent;C=os.environ['C'];P=A
sys.path.insert(0,str(A if os.getenv('NEW') else P))
import piazza
from piazza import Map
world=np.load(Path(os.environ['B42'])/'world.npy','r')
ids=np.load(P/'extended.npy')
ar=world[ids];geometry=np.load((A if os.getenv('NEW') else P)/'facade.npy')
alpha=[cv2.imread(str(C+'/flight25/'+name+'.png'),-1)[:,:,3].copy() for name in ['foliage','leafclose','sakura']]
dll=ct.CDLL(str(A/'courtyard.so'))
v=ct.c_void_p
dll.initH.argtypes=[v,ct.c_int,v,ct.c_int,v,v,v];dll.initH.restype=None
dll.initH(ar.ctypes.data,len(ar),geometry.ctypes.data,len(geometry),None,None,(Map*3)(*[Map(x.ctypes.data,*x.shape[::-1]) for x in alpha]))
dll.probe.argtypes=[v,v,ct.c_int,v,v,v];dll.probe.restype=None
ids=ids.astype(np.int32)
def probe(A,B):
 A,B=[np.ascontiguousarray(i,np.float32) for i in np.broadcast_arrays(A,B)]
 ix=np.empty(A.shape[:-1],'i');depth=np.empty_like(ix,'f4')
 dll.probe(A.ctypes.data,B.ctypes.data,ix.size,ids.ctypes.data,ix.ctypes.data,depth.ctypes.data)
 return ix,A+(B-A)*depth[...,None]
