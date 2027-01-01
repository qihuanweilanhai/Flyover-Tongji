"""V49 with V50 courtyard extension. Three separated habitats. IDs and centres in the underlying V42 world frame."""
from random import Random
from math import pi,sin,cos,sqrt
import numpy as np
import geo
from geo import box,place,tube,tri,col
from leafdetail import fan,mix,off,tint
from loquat import loquat
from metasequoia import feathers
# Whole trunk axes, including those of the earlier water-side row, are stationary.
loquats=[(-100.42,856.78,4.96,1.74,710),
         (-99.13,856.40,6.29,2.14,834),
         (-97.76,856.95,5.38,1.82,615)]
trees=[]
def plant(x,y,h,r,seed,limit=858.235):
 beg=len(geo.vertices)
 loquat(x,y,h*1.042,r*1.084,seed)
 points=np.frombuffer(geo.vertices,'f4',offset=beg*4).reshape(-1,9)
 v=points[:,1]
 # The leeward crown turns along the wall. A monotone distance function avoids a cut hedge face.
 threshold=y+.84
 v[:]=np.minimum(v,threshold)+(limit-threshold)*np.tanh(np.maximum(0,v-threshold)/(limit-threshold))
 points[:,2]+=.148
 trees.append((seed,beg//27,len(geo.vertices)//27))
def landscape(row):
 trees.clear()
 g=Random(68188)
 u=g.uniform; pick=g.choice
 evergreen=['3e633a','42683e','4c6940','587842','567432','51703b','678348','415b33']
 spring=['5d7d35','627c3d','789642','799344','738a45','587134']
 # Low filaments at the outer edge of the raised planting beds.
 def clump(x,y,z,r,bend=0):
  for j in range(13):
   a=j*2.39996+u(-.2,.2)
   c=col(pick(spring if j%3 else evergreen))
   L=r*u(.55,1.22)
   start=off((x,y,z),a,r*.061,0.)
   P=off(start,a,.43*L,.7*L)
   Q=off(P,a,.34*L,-u(.02,.39)*L)
   l=off(P,a+1.57,L*.047,.0)
   k=off(P,a-1.57,L*.047,.0)
   tri(start,l,k,c);tri(l,k,Q,c)
 def shoot(p,a,r,gain,leaf,nu):
  clr=col(pick(leaf))
  for j in range(nu):
   turn=a+2.39996*j+u(-.26,.26)
   L=r*u(.78,1.12)
   fan(p,turn,u(-.73,1.01),L,L*u(.57,1.01),tint(clr,gain*u(.79,1.12)),2,g,True)
 def shrub(x,y,z,rx,ry,h,amount=47):
  base=(x,y,z-.028)
  for j in range(amount):
   a=2.39996*j; v=u(-.03,.09)+(j+.08)/amount; f=sqrt(max(.05,1.-v*v))
   P=(x+rx*cos(a)*f*u(.59,.91),y+ry*sin(a)*f*u(.59,.91),z+h*max(.07,v)*.79)
   Q=mix(base,P,.47)
   tube(base,Q,.017,'6e593d',4,.008)
   tube(Q,P,.009,'564635',3,.003)
   shoot(P,a,min(.48,rx*.52),.79+.26*v,evergreen,6)
   shoot(mix(Q,P,.58),a+.51,min(.38,rx*.4),.72+.24*v,evergreen,4)
 def raised(x,y,w,d,brick=False):
  body='986e56' if brick else '979183'
  top='b6957e' if brick else 'c1bbae'
  box(x,y,.203,w,d,.204,body)
  box(x,y,.303,w-.18,d-.18,.051,'594e36')
  for side in (-1,1):
   box(x+side*(w/2-.053),y,.329,.111,d,.053,top)
   box(x,y+side*(d/2-.053),.33,w-.202,.111,.051,top)
  for i in range(int(w*3.4)):
   clump(x+u(-w*.46,w*.46),y+u(-d*.33,d*.33),.308,u(.14,.27))
 def bedtree(x,y,h,r,seed):
  # Compact, glossy broadleaf tree beside the podium; trunk and foliage stay inside
  # the planted strip, clear of bike bays, canopy columns and facing footway.
  local=Random(seed);t=local.uniform
  bark=['605042','655749','584b3e','675440']
  A=(x,y,.293);B=(x+.045,y-.04,.83);C=(x+t(-.12,.04),y+.005,h*.398)
  tube(A,B,.113,local.choice(bark),9,.078)
  tube(B,C,.080,local.choice(bark),8,.056)
  for i in range(10):
   a=2.4*i; l=r*t(.52,1.)*(1-.37*(i/10)**3)
   D=(C[0]+l*cos(a)*.48,C[1]+l*sin(a)*.34,h*(.47+.018*i))
   E=(C[0]+l*cos(a),C[1]+l*sin(a)*.67,h*(.58+.038*i))
   tube(C,D,.042,local.choice(bark),5,.024)
   tube(D,E,.024,local.choice(bark),5,.009)
   for j in range(10):
    q=mix(D,E,t(.04,1));az=a+t(-1.7,1.7);s=r*t(.15,.41)
    b=(q[0]+s*cos(az),q[1]+s*.48*sin(az),q[2]+t(.13,.57))
    tube(q,b,.009,local.choice(bark),4,.003)
    for m in range(3):
     c=mix(q,b,.35+m*.325)
     shoot(c,az+t(-1.1,.96),t(.29,.53),.86+.17*(i/10),evergreen if i<7 else spring,6)
 # Preserve the laboratory-side redwoods exactly, including their roots.
 for j,(x,y,h,r) in enumerate(row):
  with place(x,y,(j+8)*2.398,.186):feathers(h,r,low=h*.274)
  if j<3:
   box(x,y,.159,1.66,1.76,.156,'a19c8e');box(x,y,.219,1.46,1.56,.072,'5d513e')
   for s in [-1,1]:
    box(x+s*.78,y,.247,.113,1.76,.065,'bdb5a4')
    box(x,y+s*.825,.247,1.54,.112,.065,'bdb5a4')
  for k in range(18):clump(*off((x,y,.23),k*2.4,u(.38,.7),.0),u(.23,.42))
 # The row emerges through a low strip of mondo grass beside the laboratory.
 with place(-116.367,823.81,-.0205):
  box(0,0,.176,2.96,23.51,.132,'665e44')
  for sign in [-1,1]:
   box(sign*1.447,0,.221,.114,23.48,.19,'a19a8d')
   box(0,sign*11.737,.221,2.98,.121,.19,'999584')
  for j in range(382):clump(u(-1.33,1.33),u(-11.5,11.5),.236,u(.26,.52))
 # Small group by the last bay.
 # The filled window bays remain clear, as does the left cycle stand.
 for i,p in enumerate(loquats):plant(*p)
 box(-99.06,856.99,.186,6.95,2.51,.166,'5c6138')
 box(-99.06,855.72,.202,7.05,.104,.18,'9e998e')
 for j in range(60):clump(u(-102.28,-95.83),u(855.91,857.97),.264,u(.136,.31))
 for x in (-102.58,-92.01):box(x,856.97,.206,.101,2.59,.185,'9e998e')
 # Shared bicycles near the first two bays, leaving the sealed central wall in view.
 from court9 import bicycle
 for j in range(8):
  bicycle(-118.94+j*.87+u(-.06,.06),857.18+u(-.12,.1),u(-1.86,-1.34),pick(['cf9735','3695aa','ecae37','415249']))
 # Aligned with the curving facade, behind the brick driveway.
 for j in range(9):
  bicycle(-97.6+u(-.18,.23),784.63+j*.751,3.20+u(-.22,.21),pick(['d9ac2f','398da5','deaa38','527783']))
 # Court facade coordinates. The negative side is beyond the canopy.
 with place(-92.9,827,-pi/2-.051):
  raised(-16.77,-1.724,4.91,2.69)
  start=len(geo.vertices)
  bedtree(-17.72,-1.626,5.02,1.47,311)
  bedtree(-15.68,-1.702,3.81,1.135,979)
  for j in range(5):shrub(-18.52+j*.89,-2.28,.342,.65,.53,u(.66,1.04),28)
  for j in range(12):clump(-18.75+j*.359,-2.724,.312,u(.19,.293))
  p=np.frombuffer(geo.vertices,'f4',offset=start*4).reshape(-1,9)
  c,s=cos(-pi/2-.051),sin(-pi/2-.051)
  a=c*(p[:,0]+92.90)+s*(p[:,1]-827)
  b=-s*(p[:,0]+92.90)+c*(p[:,1]-827)
  def bent(x,r,free):
   return np.sign(x)*(np.minimum(abs(x),free)+(r-free)*np.tanh(np.maximum(0,abs(x)-free)/(r-free)))
  a=-16.77+bent(a+16.77,2.34,1.96)
  b=-1.724+bent(b+1.724,1.245,.990)
  p[:,0]=-92.90+c*a-s*b;p[:,1]=827+s*a+c*b
  del p
  # Deliberately break the mass of the outer hedges around the lettering.
  raised(22.87,-1.817,7.41,2.19)
  raised(32.82,-1.47,12.24,2.00)
  for x,y,r,h in [(20.71,-1.66,1.16,1.96),(22.46,-1.83,1.26,2.79),(23.83,-1.78,1.37,3.12),(25.47,-1.73,1.05,2.16),(28.44,-1.52,.7,1.35),(31.17,-1.56,.72,1.34),(34.31,-1.41,.87,1.52),(37.8,-1.36,.83,1.43)]:
   shrub(x,y,.31,r,min(r,.88),h,round(65*r))
  for x in (-9.806,9.887):
   for j in range(23):
    a=j*2.39996;v=(x,-1.296,.839)
    for m in range(1,10):
     p=m/9.
     w=off((x,-1.296,.839),a,.96*p,(1.92+.21*cos(7*a)-1.48*p)*p)
     tube(v,w,.01,'758b41',3)
     for s in (-1,1):tri(w,off(w,a+s*.74,.19-.11*p,.027),off(w,a,.061,-.021),pick(evergreen))
     v=w
 # Narrow mulched strip around the two existing plant bases inside the return.
 raised(-89.52,863.92,6.23,2.92)
 for i in range(21):
  clump(-92.33+i*.284,862.83+u(-.09,.11),.322,u(.22,.39))
 # Continue the low granite curb to the return, preserving the paved approach.
 box(-93.775,856.99,.186,3.62,2.51,.166,'5c6138')
 box(-93.755,855.72,.202,3.555,.104,.18,'9e998e')
 for x in (-96.8,-95.15,-93.4,-92.51):
  shrub(x,857.62,.251,.434,.421,u(.49,.755),19)
 for j in range(84):
  clump(u(-95.85,-92.237),u(855.90,858.04),.254,u(.184,.362))
 for j in range(22):
  clump(-96.11+.173*j,855.922+u(0,.22),.264,u(.226,.414))
 # Larger broadleaf tree near the return. Train the crown toward the open court.
 plant(-93.71,856.788,7.30,2.345,591,858.135)
