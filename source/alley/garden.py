import random
rr=random.Random(50126)
j=rr.uniform
def wallrun(x,y,x1,y1,h):
 bar(x,y,x1,y1,-.017,h,(127,-1,1,31))
 bar(x-.019,y-.023,x1+.019,y1+.023,h,h+.064,(163,0,1,30))
 bar(x-.007,y-.009,x1+.007,y1+.009,h-.032,h,(82,-2,3,30))
def bed(x,y,x1,y1,h):
 wallrun(x,y,x1,y+.168,h)
 wallrun(x,y1-.168,x1,y1,h)
 wallrun(x,y+.168,x+.168,y1-.168,h)
 wallrun(x1-.168,y+.168,x1,y1-.168,h)
 pave(x+.168,y+.168,x1-.168,y1-.168,h-.077,(72,-4,6,29))
# Individual folded leaves along the silhouette of an irregular, multi-stem evergreen hedge.
# The core, leaflets and twigs are in fixed 3D coordinates, bounded by planter edges.
clearances=[]
def green(x0,y0,x1,y1,z,h,lum,scale=.20):
 st=len(mesh)
 def summit(x,y):
  t=min(x-x0,y-y0,x1-x,y1-y0)
  indent=(.095+.076*sin(4.49*y+.3*x))*cos(2.7*x+1.84*y)+.045*sin(7.8*y+x*.71)
  if y0>487 and y0<488:indent+=.059*cos(y*3.4)-.24*max(0.,(y-492.)/2)
  return z+h*(.845+indent+.074*sin(2.8*x+1.5*y)+.06*cos(4.1*y-1.2*x)+.031*sin(13.4*x+14.3*y)-.27*max(0,1-t/.185)**2)
 def cl(a,b):return max(x0,min(x1,a)),max(y0,min(y1,b))
 def sprig(a,b,c,th,n,fine):
  v=j(.076,.156) if fine else j(.061,.118)
  ax,ay=cos(th),sin(th);dx,dy=v*ax*.56,v*ay*.56
  A,B=cl(a+dx,b+dy);A=max(x0+.003,min(x1-.003,A));B=max(y0+.003,min(y1-.003,B))
  face((a-.005*ay,b+.005*ax,c),(a+.005*ay,b-.005*ax,c),(A+.002*ay,B-.002*ax,c+v),(A-.002*ay,B+.002*ax,c+v),(54,-8,3,24))
  tint=j(-8,7)+9*cos(5.3*a-3.75*b)
  for k in range(n):
   p=(k+.41)/n
   t=th+2.41*k+j(-.57,.57)
   rx,ry=cos(t),sin(t)
   u,vv=cl(a+p*dx,b+p*dy);w=c+p*v
   L=j(.058,.135)*(1.05-.24*p);r=L*j(.18,.32);lift=L*j(.04,.91)
   ox,oy=L*rx,L*ry
   roll=j(-.54,.54)*r
   def pt(td,sd,f):return (*cl(u+td*ox+sd*ry*r,vv+td*oy-sd*rx*r),w+td*lift+sd*roll+f*L)
   l=lum+j(-11,13)+tint+p*22
   co=(l,-30+j(-7,6)-.42*tint,-14+j(-4,4)+.24*tint,53)
   a1=(u,vv,w);tip=pt(1,0,0);l1=pt(.47,1,.034);l2=pt(.49,-1,.052)
   if fine:
    mid=pt(.48,0,.128)
    face(a1,l1,tip,mid,co)
    face(a1,mid,tip,l2,(l-10,-23,-15,53))
   else:face(a1,l1,tip,l2,co)
 depth=.12
 u1,v1=x1-x0,y1-y0
 nx=max(2,round(u1/scale));ny=max(2,round(v1/scale))
 pts=[]
 for i in range(nx+1):
  R=[]
  for k in range(ny+1):
   x=x0+.088+(u1-.176)*i/nx;y=y0+.088+(v1-.176)*k/ny
   R.append((x,y,max(z+.092,summit(x,y)-j(.092,.152))))
  pts.append(R)
 for i in range(nx):
  for k in range(ny):
   a,b,c,e=pts[i][k],pts[i+1][k],pts[i+1][k+1],pts[i][k+1]
   face(a,b,c,e,(lum*.72+j(-4,4),-19,-13,53))
   for q in range(3):
    x=j(a[0],b[0]);y=j(a[1],e[1])
    sprig(x,y,(a[2]+b[2]+c[2]+e[2])*.25-.04,j(0,6.28),6,q==0)
 ring=pts[0]+[r[-1] for r in pts[1:]]+pts[-1][-2::-1]+[r[0] for r in pts[-2:0:-1]]
 for i,b in enumerate(ring):
  a=ring[i-1];m=lum*.58+j(-4,4)
  face((*a[:2],z),a,b,(*b[:2],z),(m,-18,-14,53))
  v=math.atan2(b[1]-a[1],b[0]-a[0])+pi/2
  for r in range(max(1,round((a[2]-z)/.123))):
   t=j(.11,.89)
   sprig(a[0]*(1-t)+t*b[0],a[1]*(1-t)+t*b[1],j(z+.036,a[2]-.03),v+j(-.69,.69),5,False)
 # Taller shoot clusters and occasional yellow-green new growth, fading at the lip.
 for i in range(int(u1*v1*8)):
  px,py=j(x0+.15,x1-.15),j(y0+.15,y1-.15)
  if cos(2.7*px+py*2.33)<-.23:continue
  az=j(0,6.28);ht=max(z+.075,summit(px,py)-.132)
  sl=j(.092,.192)
  for k in range(4):
   d1=az+1.618*k
   a1,b1=px+.078*cos(d1),py+.078*sin(d1)
   hh=ht+sl*j(.78,1.12)
   face((px-.004,py,ht-.06),(px+.004,py,ht-.06),(a1+.003,b1,hh),(a1-.003,b1,hh),(65,-11,4,24))
   sprig(a1,b1,hh,d1,6,True)
 lo,hi=np.array([x0,y0,z-.035]),np.array([x1,y1,z+h+.68])
 pts=np.array([v[:3] for tri in mesh[st:] for v in tri])
 assert np.all(pts>=lo-1e-6) and np.all(pts<=hi+1e-6), (lo,hi,pts.min(0),pts.max(0))
 clearances.append((len(pts)//3,pts.min(0),pts.max(0)))
def bush(x,y,u,v,b,h,L,scale=.20):
 bed(x,y,u,v,b)
 green(x+.195,y+.195,u-.195,v-.195,b-.077,h,L,scale)
# Grade barrier across the forecourt, with a low central crown so that the exit remains visible.
bush(-382.81,484.90,-373.27,486.27,.58,.61,80,.173)
bush(-384.60,482.89,-380.09,484.83,.57,.84,71,.185)
bush(-376.66,481.33,-374.91,484.83,.54,.70,79,.186)
wallrun(-383.545,485.01,-382.814,485.243,.58)
wallrun(-373.262,485.01,-372.51,485.243,.58)
# Plant cool shaded banks with a brighter, low parsley-green return either side of the threshold.
bush(-378.57,487.45,-376.65,494.49,.423,1.085,72,.178)
bush(-372.90,487.45,-371.48,494.49,.421,.99,81,.173)
bush(-379.01,494.58,-376.65,495.91,.378,.74,103,.158)
bush(-372.90,494.58,-370.13,495.91,.378,.72,98,.158)
bush(-381.54,486.35,-378.66,489.92,.443,1.46,68,.225)
bush(-378.43,499.17,-376.56,500.60,.296,.82,73,.22)
bush(-372.98,499.17,-368.21,500.60,.296,.84,72,.22)
bush(-378.98,508.04,-376.50,509.61,.317,.86,67,.242)
bush(-372.98,508.04,-368.06,509.61,.317,.96,70,.242)
for x in [-377.43,-371.57]:
 green(x-.44,528.31,x+.44,535.02,.132,.95,66,.237)
print('planter leaf faces',sum(e[0] for e in clearances),'traces',len(clearances))
np.savetxt('plant-bounds.txt',np.array([[n,*a,*b] for n,a,b in clearances]),fmt='%.4f')
