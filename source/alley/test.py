import os,sys,numpy as np,cv2,time
from pathlib import Path
import piazza
cv2.setNumThreads(1)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
cache=None
def _match_plate(buf,clear,m):
 # look42 applies a different global print to the tree-free exposure. Recover
 # its inverse from paired 16px cells outside the hull, before compositing.
 # Work in the same limited-range Y, U(V), V basis as the original print.
 def scan(im):
  return np.stack([cv2.resize(a,(240,135),interpolation=cv2.INTER_AREA) for a in
                (im[:2160],im[2160:2700].reshape(1080,1920),im[2700:].reshape(1080,1920))]).reshape(3,-1)
 ok=(cv2.resize(m,(240,135),interpolation=cv2.INTER_AREA).ravel()==0)
 src=scan(clear)[:,ok].astype('d')
 diff=scan(buf)[:,ok]-src
 select=np.all(abs(diff)<np.array([[19.],[10.],[9.]]),axis=0)
 p=src[:,select]
 delta=diff[:,select]
 if p.shape[1]<256:return None
 lut=[]
 for ch in range(3):
  base=128.
  features=[np.ones(p.shape[1]),p[ch]-base]
  if ch==1:features.append(p[2]-128.)
  A=np.stack(features,axis=1)
  # Slightly favour highlights. Huber reweighting ignores changed shadows,
  # subpixel foliage and codec differences at architectural edges.
  prior=1.+2.*((p[0]>148)&(p[1]>133)&(p[2]<125))
  wt=prior
  for _ in range(3):
   w=A.T*wt
   coeff=np.linalg.solve(w@A+np.eye(len(features))*10,w@delta[ch])
   wt=prior/np.maximum(1.,abs(A@coeff-delta[ch])/1.2)
  grid=np.arange(256,dtype='f')
  shift=coeff[0]+coeff[1]*(grid-base)
  if ch==1:shift=shift[:,None]+coeff[2]*(grid[None,:]-128.)
  lut.append(np.clip((grid[:,None] if ch==1 else grid)+shift,16,235 if ch==0 else 240).astype('f'))
 return lut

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
 if not m.any():return
 lut=_match_plate(buf,clear,m)
 for index,(u,v,h) in enumerate([(0,2160,3840),(2160,2700,1920),(2700,3240,1920)]):
  h1=(v-u)*3840//h; dst=buf[u:v].reshape(h1,h);src=clear[u:v].reshape(h1,h)
  if index<2:msk=cv2.resize(m,(h,h1),interpolation=cv2.INTER_LINEAR)
  x,y,ww,hh=cv2.boundingRect(msk)
  if ww*hh==0:continue
  z=np.s_[y:y+hh,x:x+ww]
  t=msk[z].astype('f')*(w/255)
  if lut is None:adjusted=src[z].astype('f')
  elif index==1:adjusted=lut[1][src[z],clear[2700:].reshape(1080,1920)[z]]
  else:adjusted=cv2.LUT(src[z],lut[index])
  dst[z]=np.rint(dst[z]+(adjusted-dst[z])*t)
