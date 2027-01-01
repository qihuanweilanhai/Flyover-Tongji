import numpy as np,os
w=np.load(os.path.join(os.environ['B42'],'world.npy'),'r')
c=np.load(os.environ['C']+'/kit42/camera42.npz')
if __name__=='__main__':
 print(c['pos'][[240,300,360,420,480]])
 for j in range(0,len(w),200000):
  t=w[j:j+200000];a=t[:,0];x,y,z,r,g,b,m,u,v=a.T
  ids=np.where((x<14)&(x>4)&(y>7)&(y<130)&(z>1.44)&(z<7.)&(b>1.4*r)&(m!=9)&(m!=3))[0]
  if len(ids):
   print(j,len(ids),np.unique(a[ids,3:7],axis=0)[:10]*255)
   for i in ids[:4]:
    print(i+j,t[i,:,:3].min(0),t[i,:,:3].max(0))
