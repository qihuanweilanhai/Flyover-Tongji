# World coordinates in metres. Fit walkable surfaces to the 2 visible ends of the route.
# The intervening turn and flight are inferred, not surveyed.
from scipy.interpolate import CubicSpline
from math import hypot
d=np.array([0.,1.]); d=d/np.linalg.norm(d); right=np.array([d[1],-d[0]])
base=np.array([-374.77,487.38]); W1=1.58
length=7.84
def place(x,y,z):return (*(base+d*y+right*x),z)
# Carve the return flight out of the previously uninterrupted upper deck.
# Split crossing triangles, including their shadow casters, at the same four planes.
def depoint(v):return np.array(v[:2])-base
def split(poly,vec,h):
 inside=[];outside=[]
 prev=poly[-1];u=depoint(prev)@vec-h
 for t in poly:
  v=depoint(t)@vec-h
  if (u<0)!=(v<0):
   a=tuple(k+(l-k)*u/(u-v) for k,l in zip(prev,t))
   inside.append(a);outside.append(a)
  (inside if v<0 else outside).append(t)
  prev,u=t,v
 return inside,outside
def cut(tri):
 poly=list(tri)
 for vec,h in [(d,length),(-d,0),(right,W1),(-right,W1)]:
  poly,keep=split(poly,vec,h)
  for q in range(2,len(keep)):yield keep[0],keep[q-1],keep[q]
  if len(poly)<3:return
old=mesh[:];mesh.clear()
for t in old:
 if t[0][6]==7 and max(v[1] for v in t)>487 and min(v[1] for v in t)<496:mesh.extend(cut(t))
 else:mesh.append(t)
def link(m):return (*m[:3],m[3]+20)
def rail(a,b,r,m,segments=8):
 a,b=np.array(a),np.array(b);v=b-a;v/=np.linalg.norm(v)
 u=np.cross(v,[0.,1.,0.] if abs(v[1])<.90 else [0.,0.,1.]);u/=np.linalg.norm(u)
 t=np.cross(v,u)
 def point(A,k):
  f=k*2*pi/segments
  return tuple(A+u*(r*cos(f))+t*(r*sin(f)))
 for i in range(segments):face(point(a,i),point(a,i+1),point(b,i+1),point(b,i),link(m))
def panel2(x0,y0,x1,y1,z,zp,mat):
 face(place(x0,y0,z),place(x1,y1,z),place(x1,y1,zp),place(x0,y0,zp),link(mat))
def floor2d(x0,y0,x1,y1,z,mat):
 face(place(x0,y0,z),place(x1,y0,z),place(x1,y1,z),place(x0,y1,z),link(mat))
# Under the short land bridge. Continuous curved passage, end tangents match both flights.
startp=np.array([cx,cy+end]);c1=startp+[0,6.35];c2=base-d*5.86
def under(t):
 a=1-t
 center=a**3*startp+3*a*a*t*c1+3*a*t*t*c2+t**3*base
 tangent=(a*a*(c1-startp)+2*a*t*(c2-c1)+t*t*(base-c2))
 n=np.array([tangent[1],-tangent[0]])/np.linalg.norm(tangent)
 return lambda x,z:(*(center+x*n),z)
for i in range(96):
 a,b=under(i/96),under((i+1)/96)
 face(a(-W1,zlow),a(W1,zlow),b(W1,zlow),b(-W1,zlow),link((142,-2,3,9)))
 face(a(-W1,-.105),a(W1,-.105),b(W1,-.105),b(-W1,-.105),link((115,-1,2,11)))
 for s in (-1,1):
  for x,z,h,m in [(W1,zlow,-.105,wall),(W1-.016,zlow,zlow+.161,dark),(W1-.02,zlow+.16,zlow+.196,lip),(W1-.021,-.23,-.15,dark)]:
   face(a(s*x,z),a(s*x,h),b(s*x,h),b(s*x,z),link(m))
  if i%6 in (1,2,3):
   x=s*(W1-.025)
   face(a(x,-.213),a(x,-.174),b(x,-.174),b(x,-.213),link((171,-2,1,12)))
  rail(a(s*1.458,zlow+.9),b(s*1.458,zlow+.9),.039,SILVER)
for s in (-1,1):
 rail(P(s*(w-.218),start+5.2,zlow+.88),under(0)(s*1.458,zlow+.9),.039,SILVER)
 for i in range(0,97,4):
  a=under(i/96)
  rail(a(s*1.458,zlow+.89),a(s*W1,zlow+.79),.025,STEEL)
# Open head of the stair with two runs and a rest landing.
panel2(-W1,0,W1,0,-.11,z1,wall)
h=(z1-zlow)/18;step=.310;t0=.940
floor2d(-W1,0,W1,t0,zlow,granite)
for j in range(6):floor2d(-W1,.22+.024*j,W1,.233+.024*j,zlow+.003,dark)
for i in range(18):
 t=t0+step*i+(1.24 if i>=9 else 0)
 z=zlow+i*h;zz=z+h
 t1=t+step+(1.24 if i==8 else 0)
 if i==17:t1=length
 panel2(-W1,t,W1,t,z,zz,masonry)
 floor2d(-W1,t,W1,t1,zz,offset(granite,-6+i*.23))
 floor2d(-W1,t,W1,t+.047,zz+.002,lip)
 panel2(-W1,t-.006,W1,t-.006,zz-.032,zz,lip)
 panel2(-W1,t-.003,W1,t-.003,zz-.046,zz-.032,dark)
for s in (-1,1):
 a=s*(W1-.02);b=s*(W1+.191)
 for lo,hi,z in [(0,4.31,1.18),(4.31,5.57,1.025),(5.57,6.46,.794),(6.46,7.19,.534),(7.19,length,.356)]:
  for x in (a,b):panel2(x,lo,x,hi,zlow-.03,z,wall)
  panel2(a,lo,b,lo,zlow,z,wall)
  panel2(a,hi,b,hi,zlow,z,wall)
  floor2d(a-.025*s,lo,b+.025*s,hi,z+.051,WHITE)
  for x in (a-.025*s,b+.025*s):panel2(x,lo,x,hi,z,z+.051,lip)
  for y in (lo,hi):panel2(a-.025*s,y,b+.025*s,y,z,z+.051,lip)
 # flank and reveal. Short cap returns at staggered ends.
 for dist,z,thi,m in [(.194,.212,.255,dark),(.197,.255,.294,lip)]:
  panel2(s*(W1+dist),0,s*(W1+dist),length,z,thi,m)
 for t in (0,4.31,5.57,6.46,7.19):
  hi=1.18 if t<4 else 1.025 if t<5 else .794 if t<6 else .534 if t<8 else .356
  panel2(a,t-.001,b,t-.001,hi-.014,hi+.051,lip)
 x=s*(W1-.122)
 points=[(0,zlow),(.43,zlow),(t0-step,zlow),(t0+8*step,zlow+9*h),(t0+8*step+1.24,zlow+9*h),(t0+17*step+1.24,z1),(length-.09,z1)]
 for (t,z),(tn,zn) in zip(points,points[1:]):
  rail(place(x,t,z+.9),place(x,tn,zn+.9),.041,BRIGHT,10)
  for j in range(1+int((tn-t)/1.55)):
   u=j/(1+int((tn-t)/1.55));q=t+u*(tn-t);zq=z+u*(zn-z)
   rail(place(x,q,zq+.89),place(x,q,zq-.06),.03,post)
 rail(place(x,length-.09,z1+.90),place(x,length-.09,z1),.032,post)
def tess(fn,end,n,edge=.11):
 for i in range(n):
  u=i*end/n;v=(i+1)*end/n
  a,b=fn(u),fn(v)
  def strip(x1,x2,z,m):
   face(a(x1,z),a(x2,z),b(x2,z),b(x1,z),link(m))
  strip(-.876,.876,0,(152,-2,3,7))
  for sign in (-1,1):
   strip(.876*sign,.892*sign,0,dark)
   strip(.892*sign,.968*sign,0,(119,1,0,9))
   strip(.968*sign,sign,.001,lip)
   face(a(sign,.001),b(sign,.001),b(sign,-.3),a(sign,-.3),link(masonry))
   if i%8==5:
    face(a(.901*sign,.002),a(.965*sign,.002),b(.965*sign,.002),b(.901*sign,.002),link((104,1,0,10)))
  if i==0 or i==n-1:
   f=a if i==0 else b
   face(f(-1,0),f(1,0),f(1,-.308),f(-1,-.308),link(masonry))

# The outlet centre was back-projected from the hedge in the marked view at frame 5166.
q=base+d*length
def s1(t):
 a=t/(501.937-q[1])
 g=max(0.,min(1.,(a-.30)/.7))
 return lambda x,h:(q[0]+x*(1.58+.065*a),q[1]+t,h+.205-.084*g*g*(3-2*g))
tess(s1,501.937-q[1],48)
for t in (.29,.485,.68):
 floor2d(-1.30,length+t,1.30,length+t+.165,.209,(169,-10,11,9))
for side in (-1,1):
 for i in range(18):
  v=side*(1.41+i*.012)
  floor2d(v,length+.082,v+.006,length+.927,.21,dark)
# The existing road surface runs from y=501.937 to y=507.625; keep it clear.
# Dropped kerbs at both edges. Offset to pass existing trunks and the hedge without cutting them.
def far(t):
 y=507.625+t
 a=max(0,min(1,t/4.69));g=a*a*(3-2*a)
 # Bellmouth set into the lawn. A small-radius granite corner expands out to the south apron.
 r=max(0,min(1,(y-535.67)/2.81));h1=(1-math.sqrt(1-.998*r*r))/.95528
 center=-374.77+.27*g
 width=1.56-.56*g+1.285*h1
 z=np.interp(y,[507.625,509.12,516,530,538.23,538.48],[.121,.168,.19,.196,.207,.186])
 return lambda x,h:(center+x*width,y,z+h)
tess(far,538.48-507.625,180)
# Drain slots at the foot of each dropped kerb, no invented striping on the carriageway.
for y,z,x,r in [(501.78,.128,-374.77,1.36),(507.8,.13,-374.77,1.31)]:
 for s in (-1,1):
  for j in range(4):
   rect(x-cx+s*r-.148,y-cy+.029*j-.064,x-cx+s*r+.148,y-cy+.029*j-.052,z,link(dark))
print('total',len(mesh),'exit at',q)

# Tongji aerial 55. A shallow perpendicular bank of parking places runs
# along the cross street. The corner is kept clear of the pedestrian route.
def pave(x,y,q,r,z,m):
 face((x,y,z),(q,y,z),(q,r,z),(x,r,z),m)
def bar(x,y,u,v,z1,z2,m):
 block((x+u)/2-cx,(y+v)/2-cy,u-x,v-y,z1,z2,m)
pave(-391.76,507.625,-379.17,512.92,.124,(109,-1,1,47))
bar(-391.91,507.625,-391.76,513.02,-.08,.214,(124,0,1,49))
bar(-379.17,507.625,-379.02,513.02,-.08,.218,(134,0,1,49))
bar(-391.76,512.92,-379.17,513.02,-.08,.217,(139,0,1,49))
for j in range(6):
 x=-391.66+2.465*j
 pave(x,507.85,x+.078,512.86,.127,(164,0,0,50))
 if j<5:
  for side in (.34,1.59):
   bar(x+side,512.133,x+side+.56,512.254,.123,.212,(82,0,0,50))
# Use the existing paving as aggregate, insert the dark stone joints shown
# around the lobby landing, avoiding existing planting, railings and people.
for xx in [-385.184,-379.644,-374.104,-368.564,-363.024,-357.484]:
 pave(xx-.068,538.515,xx+.068,547.56,.188,(108,0,0,50))
for yy in (538.74,546.87):
 pave(-386.5,yy,-355.28,yy+.126,.194,(117,0,1,50))
# Light returns set into the low kerb with a thin recessed drain at the joint.
for i in range(16):
 x=-376.72+i*.277
 pave(x,538.52,x+.26,538.58,.191,(91,0,0,50))

# Guarding the head of the lower landing.
bar(-376.54,487.156,-373.0,487.38,-.08,1.095,link(wall))
bar(-376.56,487.136,-372.98,487.38,1.095,1.15,link(lip))
exec(compile((root/'garden.py').read_text(encoding='utf-8'),'garden.py','exec'))
