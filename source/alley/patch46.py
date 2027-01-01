import numpy as np, cv2, os
from pathlib import Path
from . import piazza46 as piazza
cv2.setNumThreads(1)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
cache=None
def patch(k,buf,clear):
 global cache
 if cache is None:cache=np.load(Path(os.environ['B42'])/'world.npy','r')[4960966:4961560,:,:3].copy().reshape(-1,3)
 if piazza.lib is None:piazza.setup()
 c=piazza.cams[k];q=cache-c[:3]
 pos=q@c[3:12].reshape((3,3)).T
 pos=pos[pos[:,2]>.015]
 if not len(pos):return
 xy=pos[:,:2]*(np.array([1,-1])*c[12]/pos[:,2:3])+[1920,1080]
 hull=cv2.convexHull(np.clip(np.round(xy/4),-30000,30000).astype('int32'))
 m=np.zeros((540,960),'u1')
 cv2.fillConvexPoly(m,hull,255);m=cv2.dilate(m,np.ones((31,31),'u1'));m=cv2.GaussianBlur(m,(29,29),5)
 w=smooth((k-5029)/11)
 for index,(u,v,h) in enumerate([(0,2160,3840),(2160,2700,1920),(2700,3240,1920)]):
  h1=(v-u)*3840//h; dst=buf[u:v].reshape(h1,h);src=clear[u:v].reshape(h1,h)
  if index<2:msk=cv2.resize(m,(h,h1),interpolation=cv2.INTER_LINEAR)
  x,y,ww,hh=cv2.boundingRect(msk)
  if ww*hh==0:continue
  z=np.s_[y:y+hh,x:x+ww]
  t=msk[z].astype('f')*(w/255)
  dst[z]=np.rint(dst[z]+(src[z].astype('f')-dst[z])*t)
