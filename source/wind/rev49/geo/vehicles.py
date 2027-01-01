"""Parked fleet. Local +X points to the nose, origin at pavement level."""
from math import sin,cos,pi
from random import Random
import geo
from geo import tri,quad,box,place,tube,col

west=(793.1,796.2,799.5,805.7,808.6,812.1,815.4,818.5,825.9,829.2,835.9,839.2,845.7,848.6)
east=(807.5,810.9,841.4,844.7,848.0,851.3)
def car(c,suv,length,i):
 paint=(*col(c)[:3],26)
 glass=(*col(['283947','23333d','30414a'][i%3])[:3],23)
 jet='171c21';rim='bec3c5';steel='7e898c'
 R=.358 if suv else .327
 w=.944 if suv else .899
 a=.126 if suv else 0
 def F(x,y,z):return x*length,y,z
 # Swept cross-sections from the rear bumper into the front valance.
 xs=[(-2.30,.80,.865),(-2.22,.953,.949),(-1.99,.993,1.005),(-1.52,1,.999),
     (-.65,.99,.947),(.55,.995,.918),(1.24,1,.899),(1.78,.975,.857),
     (2.142,.935,.776),(2.267,.814,.726),(2.294,.725,.672)]
 def ring(x,r,h):
  t=w*r;z=h+a
  return [F(x,y,k) for y,k in [
    (-.90*t,.194+a*.59),(-.978*t,.285+a),(-t,z-.187),(-.961*t,z-.052),
    (-.855*t,z-.007),(-.48*t,z+.019),(0,z+.022),(.48*t,z+.019),(.855*t,z-.007),
    (.961*t,z-.052),(t,z-.187),(.978*t,.285+a),(.90*t,.194+a*.59)]]
 body=[ring(*q) for q in xs]
 for p,q in zip(body,body[1:]):
  for j in range(len(p)):
   quad(p[j-1],q[j-1],q[j],p[j],jet if j in (0,1,12) else paint)
 for r in (body[0],body[-1]):
  for j in range(1,len(r)-1):tri(r[0],r[j],r[j+1],paint)
 # Curved roof, smoked windshield and rear glass. Thick A, B, C pillars.
 top=1.656 if suv else 1.438
 rear=-2.065 if suv else -1.625
 D=-1.626 if suv else -.856
 xz=[(rear,.99+a,.812),(D,top-.046,.69),(D+.21,top,.702),(.266,top-.011,.685),(.403,top-.057,.676),(1.31,.883+a,.815)]
 def crown(x,z,v):return [F(x,v*t,z+.042*(1-t*t))for t in (-1,-.93,-.51,0,.51,.93,1)]
 roof=[crown(*q) for q in xz]
 for j,(p,q) in enumerate(zip(roof,roof[1:])):
  for k in range(6):quad(p[k],q[k],q[k+1],p[k+1],glass if j in (0,4) and k not in (0,5) else paint)
 # Return the upper glass into the sheet metal: no open slit around either screen.
 for edge in (roof[0],roof[-1]):
  def lower(pt):return (pt[0],pt[1],pt[2]-.164)
  for p,q in zip(edge,edge[1:]):quad(p,q,lower(q),lower(p),paint)
 for s in (-1,1):
  idx=0 if s<0 else -1
  def low(t):return F(t,.839*s,.971+a-.031*(t+1.63))
  for j in range(5):
   p=roof[j][idx];q=roof[j+1][idx]
   quad(p,q,low(xz[j+1][0]),low(xz[j][0]),paint if j==1 else glass)
   x0,x1=xz[j][0],xz[j+1][0]
   quad(low(x0),low(x1),F(x1,.815*s,.768+a),F(x0,.815*s,.768+a),paint)
  for j in (0,-1):
   xx=xz[j][0]
   pt=roof[j][idx]
   if j==-1:tri(pt,low(xx),F(xx,.815*s,.768+a),paint)
   else:quad(pt,low(xx),F(xx,.815*s,.768+a),(pt[0],pt[1],.768+a),paint)
  A=roof[0][idx];B=roof[1][idx];C=roof[-2][idx];E=roof[-1][idx]
  tube(A,B,.048,paint,6)
  tube(C,E,.039,paint,6)
  tube(low(rear),low(1.31),.024,rim,5)
  tube(low(-.235),F(-.253,s*.700,top-.004),.052,jet,6)
  if suv:
   tube(low(-1.217),F(-1.182,s*.717,top-.011),.036,jet,6)
   tube(F(-1.59,s*.564,top+.034),F(.207,s*.558,top+.044),.023,steel,6)
  for x in [-1.071,.03]:
   box(x*length,s*(w-.015),.814+a,.185,.051,.034,rim if i%3 else paint)
  box(.827*length,s*.91,1.018+a,.088,.224,.041,jet)
  box(.861*length,s*1.008,1.057+a,.172,.186,.098,paint,s*.16)
  box(.775*length,s*1.011,1.058+a,.016,.157,.07,glass)
  box(0,s*(w-.033),.256+a*.65,2.14,.046,.036,steel)
  # Wheel and concentric machined lip, brake rotor, spokes, hub.
  for x in (-1.422,1.413):
   def point(radius,angle,lateral):
    return (x*length+radius*cos(angle),s*(w+lateral),R+radius*sin(angle))
   def disk(y0,y1,r,clr,N=16):
    tube(point(0,0,y0),point(0,0,y1),r,clr,N)
   disk(-.201,.032,R,'1f2326',20)
   disk(.032,.041,R*.759,steel)
   disk(.041,.046,R*.685,'41494e')
   disk(.046,.063,R*.186,rim,8)
   for k in range(7):
    t=k*2*pi/7
    quad(point(.04,t-.28,.052),point(.04,t+.24,.052),point(R*.699,t+.16,.052),point(R*.699,t-.034,.052),rim)
   for j in range(12):
    tube(point(R+.013,j*pi/12,.002),point(R+.013,(j+1)*pi/12,.002),.017,jet,4)
  # Paired swept lenses and red corner returns.
  def lamp(x0,x1,y0,y1,z,h,c):
   P=F(x0,s*y0,z);Q=F(x1,s*y1,z+.052)
   quad(P,Q,F(x1,s*y1,z+h+.016),F(x0,s*y0,z+h),c)
   tube(P,Q,.011,'e6eded' if x0>0 else 'ed5645',5)
  lamp(2.311,2.283,.374,.724,.564+a,.141,'bdcdd6')
  lamp(2.283,2.057,.724,.889,.617+a,.115,'9aaab4')
  lamp(-2.318,-2.309,.39,.715,.665+a,.148,'942b2e')
  lamp(-2.309,-2.071,.715,.902,.72+a,.127,'9d272d')
  box(2.299*length,s*.577,.376+a,.032,.254,.138,jet)
  box(2.319*length,s*.571,.391+a,.013,.152,.027,rim)
 box(2.294*length,0,.518+a,.033,.856,.299,rim)
 box(2.311*length,0,.521+a,.024,.808,.264,jet)
 for j in range(3):box(2.325*length,0,.443+a+.079*j,.015,.793,.014,steel)
 box(-2.311*length,0,.562+a,.043,.542,.193,jet)
 for sign in [-1,1]:
  box(sign*2.343*length,0,.519+a if sign<0 else .412+a,.031,.437,.143,'255b9b' if i%5 else '5eaf92')
 box(-2.299*length,0,.814+a,.058,1.333,.029,rim)
 box(2.343*length,0,.590+a,.024,.084,.055,rim)
def layout():
 rng=Random(37337)
 choices=['e3e2df','21252a','f0efea','c3b4a1','20272e','202f43','e9e9e6','313639','e1e1de','edece5','20252a','d2cec6','262b2f','eceae6','24304a','e5e4e2','1f2428','c6b39a','292d32','e4e4e2']
 for i,y in enumerate(west+east):
  left=i<len(west)
  x=(-111.35 if left else -99.45)+rng.uniform(-.122,.122)
  angle=(0 if left else pi)+rng.uniform(-.029,.029)
  yield (x,y,angle,choices[i],i in (0,2,5,6,8,9,11,13,15,19),rng.uniform(.953,1.016),i)
def fleet():
 for x,y,angle,c,suv,L,i in layout():
  with place(x,y,angle,.115):car(c,suv,L,i)
