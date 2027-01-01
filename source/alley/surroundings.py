from pathlib import Path
import numpy as n
import numpy as np
import os
w=n.load(Path(os.environ['B42'])/'world.npy','r')
ids=[]
for i in range(0,len(w),100000):
 a=w[i:i+100000]
 x,y,z=a[:,0,:3].T
 ok=(x>-432)&(x<-284)&(y>389)&(y<510)&(z<=59)
 j=n.flatnonzero(ok)+i
 ids.append(j[(j<4578115)|(j>=4595271)])
ids=n.concatenate(ids).astype(n.int32)
# Clogged tree, transverse bollards and the obsolete pavement rosette
for i,j in [(4960966,4961560),(3929287,3929529),(6422139,6424587)]: ids=ids[(ids<i)|(ids>=j)]
world=w
keep=[ids]
for k in range(0,len(world),150000):
 a=world[k:k+150000,:,:3]
 mask=(a[:,:,1].max(1)>=509)&(a[:,:,1].min(1)<555)&(a[:,:,0].min(1)<-348)&(a[:,:,0].max(1)>-414)
 keep.append(k+np.flatnonzero(mask))
ids=np.union1d(ids,np.concatenate(keep))
print('coverage',len(ids))
np.save('extended.npy',ids)
