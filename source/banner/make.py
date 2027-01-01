from probe import *
from pathlib import Path
D=Path(__file__).resolve().parent
c={k:c[k] for k in c}
import ctypes as ct
klist=[]; target=[]; eye=[]; q=[]
for j in [1071968,1073924]:
 for i in range(6):
  p=w[j+156*i+36:j+156*i+60,:,:3].mean((0,1),dtype=float)
  q.append(p)
  for k in range(40,486):
   r=p-c['pos'][k];f=1920/np.tan(np.deg2rad(c['hfov'][k]/2));z=r @ c['front'][k]
   if z<1 or r[1]<1: continue
   x=1920.+f*(r@c['right'][k])/z;y=1080.-f*(r@c['up'][k])/z
   if not -f*.75/z<x<3840+f*.75/z or not -f*1.25/z<y<2160+f*.79/z:continue
   klist.append((k,len(q)-1));eye.append(c['pos'][k]);target.append(p)
print('klist',len(klist),flush=True)
blocks=[]
for j in range(0,len(w),200000):
 t=w[j:j+200000]; p=t[:,:,:3]; d=p.min(1);h=p.max(1)
 sel=(d[:,0]<11)&(h[:,0]>-11)&(d[:,1]<52)&(h[:,1]>-6)&(h[:,2]>1.6)&(d[:,2]<20)&(t[:,0,6]!=9)
 blocks.append(p[sel])
ar=np.ascontiguousarray(np.concatenate(blocks))
print('tri',len(ar),flush=True)
a=np.array(eye,'f4');b=np.array(target,'f4');b[:,1]-=.021
out=np.empty((len(klist),112,55),'u1')
f=ct.CDLL(str(D/'vis.so')).visible
f.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p]
f.restype=None
f(ar.ctypes.data,len(ar),len(klist),112,55,a.ctypes.data,b.ctypes.data,out.ctypes.data)
idx=np.array(klist)
for i in range(12):
 s=idx[:,1]==i
 print(i,np.array(q[i]),idx[s&(out.max((1,2))>0),0][[0,-1]], np.round(out[s].mean((1,2))[::15]))
np.savez_compressed(D/'test.npz',q=np.array(q),kl=idx,out=out)
