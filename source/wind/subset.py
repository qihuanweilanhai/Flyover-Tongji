from pathlib import Path
import numpy as np,mmap
here=Path(__file__).resolve().parent
src=here.parent/'b42/world.npy'
def scan():
 a=np.load(src,mmap_mode='r',allow_pickle=False)
 print(a.shape,a[2449807,0,:])
 assert abs(a[2449807,0,1]-859.8)<.002
 out=[]
 for i in range(0,len(a),140000):
  p=a[i:i+140000,:,:3]
  lo=p.min(1);hi=p.max(1)
  ok=(lo[:,0]<-55)&(hi[:,0]>-270)&(lo[:,1]<910)&(hi[:,1]>580)&(lo[:,2]<66)&(hi[:,2]>.036)
  out.append((i+np.flatnonzero(ok)).astype('i4'))
  a._mmap.madvise(mmap.MADV_DONTNEED)
 ids=np.concatenate(out)
 np.save(here/'occ.npy',ids,allow_pickle=False)
 print(len(ids),len(ids)*108)
if __name__=='__main__':scan()
def read_region(ids):
 a=np.load(src,'r',allow_pickle=False)
 b=np.empty((len(ids),3,9),'f4')
 for i in range(0,len(ids),24000):
  b[i:i+24000]=a[ids[i:i+24000]]
  a._mmap.madvise(mmap.MADV_DONTNEED)
 return b
def background(clean=0,version=50):
 ids=np.load(here/'occ.npy',allow_pickle=False)
 cut=[(5633712,5634862)]
 if clean!=49 and version!=49:cut += [(5821528,5821608),(8842611,8842755)]
 if not clean:cut += [(2449903,2460579),(2469819,2469947),(6076321,6076331),(2468835,2469303),(4735335,4735573),(2449663,2449699)]
 for a,b in cut:ids=ids[(ids<a)|(ids>=b)]
 bg=read_region(ids)
 if clean:return bg
 m=bg[:,:,7]<-15
 code=-bg[:,:,7][m].astype('i4')-16
 yaw=(code>>16)*.02454369261
 length=np.take([0.,.54,1.2,1.31,0.,0.,.29,0.],(code>>3)&7)
 bg[:,:,0][m]+=np.cos(yaw)*length
 bg[:,:,1][m]+=np.sin(yaw)*length
 return bg
