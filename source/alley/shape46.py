import math
from studioH import *
tower();gallery();rotunda()
cx,cy=-388.73,456.32
def P(x,y,z):return (cx+x,cy+y,z)
axis(cx,cy,0)
def block(x,y,w,d,z0,z1,m,top=None):
 slab(x,-y+.5*d,(z0+z1)/2,w,d,z1-z0,m,top=top)
def rect(x,y,u,v,z,m):
 face(P(x,y,z),P(u,y,z),P(u,v,z),P(x,v,z),m)
def tube(A,B,r,m,n=8):
 a,b=np.array(P(*A)),np.array(P(*B))
 t=b-a;t=t/np.linalg.norm(t);u=np.cross(t,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(u,t)
 def f(p,i):return tuple(p+r*(cos(i*2*pi/n)*u+sin(i*2*pi/n)*v))
 for j in range(n):face(f(a,j),f(a,j+1),f(b,j+1),f(b,j),m)
CAMP=(-.7,.205)
z0,z1=CAMP
floor=(141,-3,4,6);floor2=(142,-2,3,7)
masonry=(143,-3,4,8);granite=(158,-3,3,9);lip=(167,-2,3,10)
dark=(75,-1,3,10);wall=(161,-4,4,11);post=(101,0,0,2)
r0=8.17;w=1.77;end=15.35;start=sqrt(r0*r0-w*w)
def ring(r1,r2,z,z2,m,slotted=True):
 n=220
 def pt(r,i,zz):
  t=math.asin(w/r) if slotted else 0.
  a=t+(2*pi-2*t)*i/n
  return P(r*sin(a),r*cos(a),zz)
 for i in range(n):face(pt(r1,i,z),pt(r1,i+1,z),pt(r2,i+1,z2),pt(r2,i,z2),m)
# Split the edge at the throat of the slot; the circle ends exactly on the two cheek walls.
n=220
lo=math.asin(w/r0)
for j in range(n):
 def node(i):
  a=lo+(2*pi-2*lo)*i/n
  return P(r0*sin(a),r0*cos(a),z0)
 face(P(-w,start,z0),P(w,start,z0),P(0,0,z0),P(-w,start,z0),floor) if j==0 else None
 face(P(0,0,z0),node(j),node(j+1),P(0,0,z0),floor)
for i in range(6):
 rr=r0+i*.382;z=z0+(z1-z0)*i/6;zz=z0+(z1-z0)*(i+1)/6
 ring(rr,rr,z,zz-.041,masonry);ring(rr-.014,rr,zz-.038,zz-.041,dark)
 ring(rr-.014,rr-.014,zz-.038,zz,lip)
 ring(rr-.014,rr+.06,zz,zz,lip);ring(rr+.06,rr+.382,zz,zz,granite)
ring(r0+6*.382,41,z1,z1,floor2)
rect(-w,end,w,41,z1,floor2)
# Recessed descending route: upper lip, sandstone flights, floor drain and a lower, glazed passage.
zlow=z0-12*.159
for i in range(12):
 a=start+.345*i
 z=z0-.159*i
 rect(-w,a,w,a+.345,z,offset(granite,-5-2.7*i))
 rect(-w,a+.305,w,a+.345,z+.002,offset(lip,-2.2*i))
 face(P(-w,a+.345,z),P(w,a+.345,z),P(w,a+.345,z-.159),P(-w,a+.345,z-.159),masonry)
rect(-w,start+.345*12,w,end,zlow,(107,-2,3,9))
for j in range(7):rect(-w,start+4.22+.018*j,w,start+4.23+.018*j,zlow+.002,dark)
block(0,end+.16,2*w+.1,.46,zlow,z1,(47,1,0,10),floor2)
block(0,end-.34,2*w,.74,-.08,z1,wall,granite)
for s in (-1,1):
 for i in range(2):
  x=s*(.42+.80*i)
  block(x,end-.12,.783,.05,zlow+.1,-.17,(30,6,-5,3))
  for z in [zlow+.14,zlow+1.41,-.16]:block(x,end-.18,.80,.07,z-.026,z+.026,MULL)
  block(x-.38,end-.16,.049,.074,zlow+.04,-.15,STEEL)
 # staggered cheeks & well caps
 for a,b,z in [(start-.055,start+.82,.36),(start+.82,start+1.64,.69),(start+1.64,start+2.48,1.01),(start+2.48,end,1.18)]:
  block(s*(w+.105),.5*(a+b),.286,b-a+.004,zlow-.04,z,wall,ALAB)
  block(s*(w+.105),.5*(a+b),.343,b-a+.009,z,z+.06,WHITE,CHALK)
 for yy in (start+.28,start+1.99,start+3.76,start+4.95):
  z=z0-max(0,min(12,(yy-start)/.345))*.159
  tube((s*(w-.218),yy,z-.045),(s*(w-.218),yy,z+.888),.033,post)
 tube((s*(w-.218),start+.1,z0+.83),(s*(w-.218),start+4.14,zlow+.88),.049,BRIGHT,10)
 tube((s*(w-.218),start+4.14,zlow+.88),(s*(w-.218),start+5.2,zlow+.88),.049,BRIGHT,10)
 # landward returns on the parapet
 block(s*(w+.7),end-.12,1.21,.252,.19,1.18,wall)
 block(s*(w+.7),end-.12,1.26,.306,1.18,1.24,WHITE)
# Fill hollow stairs at doorway, articulation and return nosings, substrate at west arcade
axis(-403.98,440.56,1.288)
for i in range(6):
 z=1.158-i*.161;d=1.374+i*.29
 slab(25,d-.018,(z-.76)*.5,24.27,.319,z+.76,ALAB,top=SHELL)
 slab(25,d-.012,z-.038,24.28,.053,.027,GREY)
slab(25,1.1,.18,24.27,1.21,1.997,ALAB,top=granite)
slab(16,0,-.39,32,.54,.96,SLATE)
axis(cx,cy,0)
for s in [-1,1]:
 block(s*1.61,end-.156,.204,.218,zlow,-.077,wall)
 block(s*.134,end-.242,.035,.058,zlow+.64,zlow+1.67,SILVER)
 block(s*(w-.023),start+2.6,.042,4.85,-.69,-.65,STEEL)
 block(s*(w-.023),start+2.7,.042,4.72,-.65,-.604,BRIGHT)
block(0,end-.746,2*w,.068,-.211,-.084,masonry)
# End the ring with a continuous stone cheek/podium edge, tracking the angle of the east steps
axis(-378.95,456.21,1.31979633)
slab(-.9,.128,-.208,8.78,.293,1.12,masonry,top=granite)
slab(-.9,.151,.368,8.81,.333,.048,dark)
slab(-.9,.157,.439,8.85,.357,.105,ALAB,top=WHITE)
for j in range(-5,4):
 slab(j,.163,.445,.012,.35,.103,GREY)
axis(-403.98,440.56,1.288)
slab(19.75,2.852,-.188,11.12,.24,1.031,masonry,top=granite)
slab(19.75,2.869,.368,11.13,.27,.081,ALAB,top=CHALK)
np.save(root/'facade46.npy',np.asarray(mesh,dtype='f4'))
