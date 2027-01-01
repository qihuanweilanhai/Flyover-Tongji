"""Tongji campus banners, projected directly from the V42 60p physical camera.
ylogo.svg from https://www.tongji.edu.cn/images/ylogo.svg. Native antialiased
1024 alpha, reduced using per-flag area and directional shutter integration.
"""
from pathlib import Path
import os
import cv2,numpy as np,ctypes as ct
D=Path(__file__).resolve().parent
with np.load(Path(os.environ['C'])/'kit42/camera42.npz') as f:
 cam={a:f[a][:485] for a in f}
with np.load(D/'test.npz') as f:
 q=f['q']
 visible={}
 for (k,j),img in zip(f['kl'],f['out']):
  if not 120<=k<470 or not img.max():continue
  visible.setdefault(int(k),[]).append((int(j),cv2.GaussianBlur(img,(5,5),.79)))
_raw=cv2.imread(str(D/'tj.png'),-1)[:,:,3].copy()
_levels={i:cv2.GaussianBlur(cv2.resize(_raw,(i,i),interpolation=cv2.INTER_AREA),(3,3),.51) for i in range(16,400,4)}
lib=ct.CDLL(str(D/'shirt.so'))
fn=lib.apply_one
fn.argtypes=[ct.c_void_p]*3+[ct.c_int]+[ct.c_void_p]*2+[ct.c_int]*4+[ct.c_float]*4+[ct.c_int]
fn.restype=None
edge=np.array([[-.33,.33,.33,-.33],[4.08,4.08,2.77,2.77],[1,1,1,1]])
dx,dz=np.meshgrid(np.array([-.294,-.28,-.267,-.25,-.241,.241,.25,.267,.28,.294]),4.104-.012*np.arange(112))
samples=np.stack([dx,dz,dx*0+1]).reshape(3,-1)
def homography(k,j):
 p=cam['pos'][k]
 f=1920./np.tan(np.deg2rad(cam['hfov'][k]*.5));r,u,z=[cam[key][k] for key in ['right','up','front']]
 a=np.array([1920*z+f*r,1080*z-f*u,z])
 return a@np.column_stack(([1,0,0],[0,0,1],[q[j,0],q[j,1],0]-p))
def apply(k,buf):
 _project(k,buf)
def apply_early(k,buf):
 if 120<=k<190:_project(k,buf)
def _project(k,buf):
 if k not in visible:return
 assert buf.dtype==np.uint8 and buf.flags.c_contiguous and buf.size==3840*3240
 src=buf.reshape(3240,3840)[:2160]
 for j,mask in visible[k]:
  h=homography(k,j)
  xy=h@edge;xy=xy[:2]/xy[2:]
  x0,y0=np.maximum(np.floor(xy.min(1)*.5).astype(int)*2,[0,0]);x1,y1=np.minimum(np.ceil(xy.max(1)*.5).astype(int)*2,[3840,2160])
  if x0>=x1 or y0>=y1:continue
  inv=np.ascontiguousarray(np.linalg.inv(h),'f4')
  mid=np.array([0.,3.67,1.])
  yn=h@mid; yp=homography(k-1,j)@mid
  speed=(yn[:2]/yn[2]-yp[:2]/yp[2])
  radius=abs(.217*(h[0,0]*yn[2]-h[2,0]*yn[0])/yn[2]**2)
  if radius<2.5: continue
  sh=min(.043,1.36/max(.01,np.linalg.norm(speed)))
  uv=inv@np.r_[yn[:2]/yn[2]+sh*speed,1.]
  du,dv=uv[:2]/uv[2]-mid[:2]
  n=int(np.clip(round(.548/.217*radius/4)*4,16,396))
  tex=_levels[n]
  pix=h@samples
  coord=(pix[:2]/pix[2]-.5).T.reshape(112,-1,2).astype('f4')
  sm=cv2.remap(src,coord,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
  ff=min(1.,17./radius)
  loc=(36 if j<6 else 40)+9*ff
  bg=np.where((sm>loc-16.)&(sm<loc+18.),sm,loc)
  prof=np.median(bg,axis=1).astype('f4')
  prof=cv2.GaussianBlur(prof[:,None],(1,5),.86).ravel()
  prof=prof*.83+np.float32(.17*loc)
  op=min(1.,(k-189)/18.) if k>=190 else min(1.,(k-119)/14.,(190.-k)/6.)
  strength=radius if k>=190 else min(13.,max(4.,4.+(radius-2.5)*4.))
  fn(buf.ctypes.data,mask.ctypes.data,tex.ctypes.data,n,inv.ctypes.data,prof.ctypes.data,int(x0),int(y0),int(x1),int(y1),float(du),float(-dv),op,float(strength),int(j>=6))
