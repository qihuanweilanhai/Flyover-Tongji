from pathlib import Path
import numpy as np, cv2
if __package__:from .bounds import bbox,p,cam
else:from bounds import bbox,p,cam
root=Path(__file__).resolve().parent
def project(k):
 q=p-cam['pos'][k];f=1920/np.tan(np.radians(.5*cam['hfov'][k]));u,v,w=[q@cam[a][k] for a in ['right','up','front']]
 return np.column_stack((1920+f*u/w,1080-f*v/w))
def patch49(k,buf):
 if not 5483<=k<5698:return
 x,y,u,v=bbox(k,margin=88)
 pts=project(k)-[x,y]
 motion=(project(k+1)-project(k-1))*.18
 hull=np.zeros((v-y,u-x),'u1')
 for sl in [slice(None,1662),slice(1662,None)]:
  points=np.vstack([pts[sl]+motion[sl],pts[sl]-motion[sl]])
  cv2.fillConvexPoly(hull,cv2.convexHull(np.round(points).astype('i')),255)
 if not hull.any():return
 dist=cv2.distanceTransform(255-hull,cv2.DIST_L2,5)
 t=np.clip((23-dist)/16,0,1);fade=t*t*(3-2*t)
 with np.load(root/'clean'/f'{k}.npz') as rf: Y=rf['yy'];C=rf['cc']
 A=buf[:2160][y:v,x:u];B=buf[2160:].reshape(2,1080,1920)[:,y//2:v//2,x//2:u//2]
 size=(max(2,(u-x)//5),max(2,(v-y)//5))
 def scan(a):return cv2.resize(a.astype('f'),size,interpolation=cv2.INTER_AREA)
 d=scan(dist);good=(d>26)&(d<81)
 w=cv2.resize(fade,B.shape[:0:-1],interpolation=cv2.INTER_AREA)
 fit=[]
 for ch,(dst,src,mask) in enumerate([(A,Y,fade),(B[0],C[0],w),(B[1],C[1],w)]):
  vals=scan(src)[good].astype(float)
  er=scan(dst)[good]-vals
  ok=abs(er)<(16 if not ch else 9);vals=vals[ok];er=er[ok]
  a=b=0.
  if vals.size>12:
   f=np.stack([np.ones_like(vals),vals-128],axis=1)
   weight=np.ones_like(vals)
   for z in range(3):
    ft=f.T*weight
    q=np.linalg.solve(ft@f+np.diag([3.,2000.]),ft@er)
    weight=1./np.maximum(1.,abs(f@q-er)/1.35)
   a=np.clip(q[0],-10.,10.);b=np.clip(q[1],-.11,.11)
  fit.append((a,b))
  lut=np.clip(np.arange(256,dtype='f')*(1+b)+a-128*b,16,240 if ch else 235).astype('f')
  dst[:]=np.round(dst+(lut[src]-dst)*mask).astype('u1')
 return fit
def patch(k,buf):
 c=patch49(k,buf)
 if __package__:from .restore50 import patch as left
 else:from restore50 import patch as left
 left(k,buf)
 return c
