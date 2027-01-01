import os
os.environ['NEW']='1'
from scan import *
import math
from math import sqrt,pi,sin,cos
from scipy.interpolate import CubicSpline
cx,cy=-388.73,456.32
end=15.35;w=1.77;start=sqrt(8.17**2-w**2)
z0,z1=-.7,.205;zlow=z0-12*.159
def P(x,y,z):return (cx+x,cy+y,z)
source=(A/'walk.py').read_text(encoding='utf-8')
for l,r in [('d=np.array','def depoint'),('startp=np.array','for i in range(96):'),('h=(z1-zlow)','floor2d(-W1,0'),('q=base+d*length','tess(far,')]:
 exec(source[source.index(l):source.index(r)].replace("tess(s1,501.937-q[1],48)","").split("for t in (.29")[0])
exec(source[source.index("def far("):source.index("tess(far,")])
def test(name,e,func):
 S=np.linspace(.004,e-.004,int(e*98)+8)
 t=np.linspace(-1.,1.,125)
 Q=np.array([[func(s,x)for x in (-1.,1.)]for s in S])
 R=Q[:,0:1,:]*(.5-.5*t[None,:,None])+Q[:,1:,:]*(.5+.5*t[None,:,None])
 ix,q=probe(R+[0,0,.035],R+[0,0,2.2])
 print(name,ix.size,'in-path obstacles',int((ix!=-1).sum()))
 if (ix!=-1).any():
  print('n',np.unique(ix[ix!=-1])[:10],q[ix!=-1].min(0).round(5),q[ix!=-1].max(0).round(5))
 ix,q=probe(R+[0,0,.035],R-[0,0,.33])
 z=(ix==-1)|(q[:,:,2]<R[:,:,2]-.008)
 print(name,'unsupported',int(z.sum()))
 if z.any():print(np.unique(ix[z])[:10],q[z].min(0).round(5),q[z].max(0).round(5))
test('down',end-start,lambda t,x:P(x*1.34,start+t,z0-min(12,int(t/.345))*.159))
test('tunnel',57,lambda t,x:under(t/57)(1.34*x,zlow))
test('up',length,lambda t,x:place(1.34*x,t,zlow+h*np.sum(t>=(t0+step*np.arange(18)+(np.arange(18)>=9)*1.24))))
test('landing-near',501.937-q[1],lambda t,x:s1(t)(x*.995,0))
test('path',538.48-507.625,lambda t,x:far(t)(x*.995,0))
test('apron',3.38,lambda t,x:(-374.50+x*.70,538.48+t,.164))
test('landing',12.022,lambda t,x:(-374.50-t,541.86+x*.70,.164))
yy,xx=np.mgrid[502.15:507.4:.03,-397:-365:.03];zz=np.ones_like(xx)
ix,q0=probe(np.stack([xx,yy,zz*.223],-1),np.stack([xx,yy,zz*4],-1))
print('cross street new obstacles',int((ix<-1).sum()),'of',ix.size)
yy,xx=np.mgrid[485.05:485.20:.01,-383.53:-372.52:.01];zz=np.ones_like(xx)
ix,q0=probe(np.stack([xx,yy,zz*.3],-1),np.stack([xx,yy,zz*2.19],-1))
print('ground shortcut open lanes',int((ix==-1).all(0).sum()),'of',ix.shape[1])
