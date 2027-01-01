import numpy as np,os
from pathlib import Path
home=Path(__file__).resolve().parent;orig=np.load(home.parent/'b42/world.npy','r')
cam=np.load(os.environ['C']+'/kit42/camera42.npz')
p=orig[np.r_[5821528:5821608,8842611:8842755],:,:3].reshape(-1,3).copy()
def bbox(k,p=p,margin=16):
 q=p-cam['pos'][k];f=1920/np.tan(np.radians(.5*cam['hfov'][k]));u,v,w=[q@cam[a][k] for a in ['right','up','front']]
 xy=np.column_stack((1920+f*u/w,1080-f*v/w))[w>.01]
 if not len(xy):return None
 x,y=np.maximum(0,np.floor(xy.min(0)-margin).astype(int));r,b=np.minimum([3840,2160],np.ceil(xy.max(0)+margin).astype(int))
 if r<=x or b<=y:return None
 return x//2*2,y//2*2,(r+1)//2*2,(b+1)//2*2
