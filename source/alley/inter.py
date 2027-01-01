import os
os.environ['NEW']='1'
from scan import *
# test plant solids against original static world using barycentric samples
bounds=np.loadtxt('plant-bounds.txt')
for i,(n,x,y,z,X,Y,Z) in enumerate(bounds):
 a,b=np.mgrid[x:X:.025,y:Y:.025]
 t=np.ones_like(a)
 l=ar[:,:,:3]
 orig,p=probe(np.stack([a,b,t*float(z)],-1),np.stack([a,b,t*(Z+.02)],-1))
 hit=orig>=0
 ind=np.logical_and(l.min(1)<np.array([X,Y,Z]),l.max(1)>np.array([x,y,z])).all(1)
 l=l[ind]
 if not len(l):continue
 sp=np.concatenate([l[:,0]*s/12+l[:,1]*t/12+l[:,2]*(12-t-s)/12 for s in range(13) for t in range(13-s)])
 sel=sp[((sp>[x,y,z])&(sp<[X,Y,Z])).all(1)]
 print(i,len(sel),sel[:1],hit.sum(),np.unique(orig[hit])[:3])
