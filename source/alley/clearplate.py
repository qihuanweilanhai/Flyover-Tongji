from pathlib import Path
import os,sys,numpy as np
C=Path(os.environ['C']);sys.path.insert(0,str(C/'kit42'))
import engine
base=engine.configure
def setup(job):
 ren,layers=base(job)
 import bank35
 orig=bank35.trim
 def trim(ar):
  ar=orig(ar)
  targets=np.load(Path(os.environ['B42'])/'world.npy','r')
  for a,b in [(4960966,4961560),(3929305,3929529)]:
   i=np.flatnonzero((ar[:,0,0]==targets[a,0,0])&(ar[:,0,1]==targets[a,0,1])&(ar[:,0,2]==targets[a,0,2]))
   for j in i:
    if np.allclose(ar[j:j+b-a,:,:3],targets[a:b,:,:3]):break
   else:raise RuntimeError((a,b,i))
   print('remove',a,b,j,flush=True)
   ar[j:j+b-a,:,2]-=90
  return ar
 bank35.trim=trim
 return ren,layers
