"""Source lamp and banner geometry in local metres.
The coordinate data in the merged scene takes precedence for projection.
Only geometry primitives, the street light and the banner arrays are included here.
"""
from math import cos,sin,sqrt,pi,atan2
from functools import lru_cache
import array
# flat soup V xyz color mat uv, batched at export
vertices=array.array('f'); groups=[]; trees=[]; labels=[]; xf=(0,0,0,1,0)
def world(p):
 x,y,z=p;u,v,w,c,s=xf
 return (u+c*x-s*y,v+c*y+s*x,w+z)
@lru_cache(None)
def col(color):
 if not isinstance(color,str):return color
 code=color.replace('#','')
 m=0
 if len(code)==7:
  m={'g':1,'e':2,'l':3,'p':4,'r':5,'b':6,'w':7,'f':8,'a':11,'t':12,'s':13}[code[0]];code=code[1:]
 if len(code)==3:code=''.join(x*2 for x in code)
 return (*[int(code[i:i+2],16)/255 for i in (0,2,4)],m)
def tri(a,b,c,color):
 v=col(color)+(0,0)
 for p in (a,b,c): vertices.extend(world(p)+v)
def quad(a,b,c,d,color):
 v=col(color)+(0,0)
 a,b,c,d=[world(p)+v for p in (a,b,c,d)]
 vertices.extend(a+b+c+c+d+a)
def prism(a,b,c,d,e,f,g,h,color):
 v=col(color)+(0,0)
 a,b,c,d,e,f,g,h=[world(p)+v for p in (a,b,c,d,e,f,g,h)]
 vertices.extend(a+d+c+c+b+a+e+f+g+g+h+e+a+b+f+f+e+a+b+c+g+g+f+b+c+d+h+h+g+c+d+a+e+e+h+d)
def box(x,y,z,w,d,h,color,ang=0):
 c=cos(ang)*.5;s=sin(ang)*.5
 u=c*w;v=s*w;m=-s*d;n=c*d
 a=x-u-m,y-v-n;b=x+u-m,y+v-n;cc=x+u+m,y+v+n;dd=x-u+m,y-v+n
 zr=z-h*.5;zt=z+h*.5
 prism((*a,zr),(*b,zr),(*cc,zr),(*dd,zr),(*a,zt),(*b,zt),(*cc,zt),(*dd,zt),color)
def tube(p,q,r,color,n,r2=None):
 x,y,z=p;dx=q[0]-x;dy=q[1]-y;dz=q[2]-z
 h=sqrt(dx*dx+dy*dy);l=sqrt(h*h+dz*dz)
 if l<1e-6:return
 c,s=(dx/h,dy/h) if h>1e-5 else (1.,0.)
 u,v=dz/l,h/l
 a=[];b=[]
 for i in range(n):
  t=(i+(.5 if n==4 else 0))*2*pi/n;k=cos(t);j=sin(t)
  offs=(c*u*k-s*j,s*u*k+c*j,-v*k)
  a.append(tuple(p[t]+offs[t]*r for t in range(3)));b.append(tuple(q[t]+offs[t]*(r2 if r2!=None else r) for t in range(3)))
 for i in range(n):quad(a[i-1],a[i],b[i],b[i-1],color)
 for i in range(1,n-1):
  tri(a[0],a[i+1],a[i],color);tri(b[0],b[i],b[i+1],color)
def beam(p,q,width,color):tube(p,q,width*.7071068,color,4)
def cyl(p,q,radius,color,n=10):tube(p,q,radius,color,n)

ivory='eae8dc'; ink='26292b'; metal='a6acac'; slate='38434a'
def disk(x,y,z,r,c,n=24):
    def p(i):
        t=i*2*pi/n
        return (x+r*cos(t),y,z+r*sin(t))
    for i in range(n):tri((x,y,z),p(i),p(i+1),c)

def lamp(x,y,h=5):
 cyl((x,y,.1),(x,y,h),.066,'484f54',6)
 box(x,y,h,.85,.45,.14,'303a41')
 box(x,y,h-.09,.65,.35,.05,'effdc8a')

def build_flags():
    for s in (-1,1):
        for j in range(8,64,8):
            x=s*7.4
            for h in (2.41,4.419):
                box(x+s*.42,j+1,h,.92,.079,.057,slate)
            box(x+s*.477,j+1,3.43,.729,.047,1.911,'95382d' if s<0 else '274c67')
            for h in (2.6,4.229):
                box(x+s*.477,j+.967,h,.723,.033,.045,'dfc692')
            disk(x+s*.477,j+.957,3.755,.217,'e1d7bb')
            disk(x+s*.477,j+.946,3.755,.162,'96432d' if s<0 else '225675')
            for i in range(4):
                box(x+s*.477,j+.955,3.314-.122*i,.293-i*.02,.034,.035,ivory)

def build_lamps():
    for s in (-1,1):
        for j in range(9,74,8):
            lamp(s*7.4,j)
