"""Detail pass for Tongji School of Humanities using the original group's dimensions.

Courtyard elevations informed by https://photo.tongji.edu.cn/tp/tpxq.htm?type=5&id=6391768d34b3d3b3d38f182f0
and scale/wing profiles checked against https://photo.tongji.edu.cn/tp/tpxq.htm?type=5&id=670b87d24943894389924b790
Spacing, vent types, window divisions and final dimensions remain estimates.
"""
from math import cos,sin,pi,sqrt
import random, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
WHITE=(170,-.5,1,0);ALAB=(158,-1,2,0);CHALK=(176,-1,2,0);SHELL=(139,-1.5,2,0);TILE=(129,-2,2,0)
GREY=(108,2,1,0);SLATE=(54,2,0,0);SHADOW=(35,3,0,0)
SILVER=(148,1,0,2);RAIL=(157,-2,1,2);BRIGHT=(175,-1,1,2);STEEL=(86,2,0,2);MULL=(117,1,0,2)
CURTAIN=(66,9,-8,1);TINT=(53,10,-9,1);DOOR=(46,6,-5,1)
RNG=random.Random(546871)
r=RNG.uniform
mesh=[]
def axis(x,y,a):
 global X,Y,C,S
 X=x;Y=y;C=cos(a);S=sin(a)
def p(x,d,z):
 return X+x*C+S*d,Y+x*S-C*d,z
def face(a,b,c,d,mat,w=0,h=0):
 # Faces are double-sided. Their normal is oriented towards the eye on hit.
 a,b,c,d=(a+mat+(0.,0.),b+mat+(w,0.),c+mat+(w,h),d+mat+(0.,h))
 mesh.append((a,b,c));mesh.append((a,c,d))
def panel(x,d,z,w,h,mat):
 a,b=x-w*.5,x+w*.5;l,t=z-.5*h,z+.5*h
 face(p(a,d,l),p(b,d,l),p(b,d,t),p(a,d,t),mat,w,h)
def slab(x,d,z,w,length,h,m,under=None,top=None,sides=None):
 # d is the outermost face. Positive d projects towards the court.
 a,b=x-w*.5,x+w*.5;l,t=z-.5*h,z+.5*h
 A,B,C,D=p(a,d,l),p(b,d,l),p(b,d,t),p(a,d,t)
 e=d-length
 E,F,G,H=p(a,e,l),p(b,e,l),p(b,e,t),p(a,e,t)
 face(A,B,C,D,m,w,h);face(C,D,H,G,top or m,w,length)
 face(E,F,B,A,under or m,w,length)
 face(H,E,A,D,sides or m,h,length);face(B,F,G,C,sides or m,h,length)
 if length>.4:face(F,E,H,G,under or m,w,h)
def offset(m,l):return (m[0]+l,*m[1:])
def reveal(x,d,z,w,h,deep,n,trans=True,style=0,glass=None):
 # Cabinet shadows, fixed side lights, alternately drawn interior shades.
 pr=.055 if w>1.32 else .047
 base=d-deep
 slab(x,d-.012,z,w+.18,.04,h+.16,SHADOW)
 glass=glass or (CURTAIN if style==0 else TINT)
 for j in range(n):
  a=x+(j+.5-n*.5)*w/n
  y=r(-14.,11.)
  blinds=r(0,1)
  panel(a,d-.006,z,w/n-.012,h-.012,offset(glass,y))
  if blinds<.46:
   ht=r(.18,.94)*h
   l=r(79.,124.)
   panel(a,d+.012,z+.5*(h-ht),w/n-.042,ht,(l+14,2.5,-1.4,5))
   panel(a,d+.014,z+.5*h-ht,w/n-.042,.041,MULL)
  if j>0:
   slab(a-w/n*.5,d+.056,z,pr,.075,h,SILVER)
   panel(a-w/n*.5+.016,d+.058,z,.012,h,BRIGHT)
 for s in (-1,1):
  slab(x+s*(.5*w+.031),d+.076,z,.079,.101,h+.10,RAIL)
  slab(x,d+.073,z+s*h*.5,w+.10,.095,.075,SILVER)
 if trans:
  slab(x,d+.061,z+.168*h,w,.064,pr,SILVER)
  panel(x,d+.064,z+.168*h+.021,w,.018,BRIGHT)
 slab(x,d+deep,z-.5*h-.108,w+.26,deep+.16,.117,ALAB,under=GREY,top=WHITE)
def grille(x,d,z,w,height,num,bars=4):
 slab(x,d-.03,z-.034,w+.067,.43,.081,SHELL,under=GREY)
 for h in range(num+1):
  u=x+w*(h/num-.5)
  slab(u,d,z+height*.5,.035,.045,height,MULL)
 for i in range(bars):
  slab(x,d+.021,z+(i+1)*height/bars,w+.037,.043,.028 if i<bars-1 else .044,RAIL if i<bars-1 else SILVER,top=BRIGHT)
def tower():
 axis(-416,469.8,pi/2-.026)
 d=7.896
 # Existing long eastern elevation. A narrow strip of stair lights breaks up
 # both large plaster runs; the original forward window spacing is retained.
 panel(0,d,17.565,56.693,34.89,WHITE)
 slab(0,d+.12,34.864,56.71,.26,.216,CHALK,under=MULL)
 for i in range(15):
  x=-25.85+i*3.69
  if i in (4,6,10):continue
  service=i in (5,11)
  w=.974 if service else (1.18 if i%5==3 else 2.01)
  if service:
   slab(x,d+.018,17.41,w+.52,.044,34.0,ALAB)
   for sign in (-1,1):slab(x+sign*(w*.5+.174),d+.10,17.41,.119,.126,34.04,CHALK)
  for j in range(10):
   z=1.92+j*3.418
   h=2.301 if service else 1.819
   reveal(x,d+.044,z,w,h,.157,1 if service else (2 if w<1.4 else 3))
   if service:
    panel(x,d+.048,z-1.736,w+.04,.787,GREY)
    for a in range(7):
     panel(x,d+.052,z-1.473-.092*a,w,.037,RAIL)
  if i in (3,7,12):slab(x+1.191,d+.102,17.46,.135,.109,34.79,CHALK,sides=SHELL)
 for k in (-26.84,-18.,17.4,26.83):
  slab(k,d+.116,17.41,.137,.153,34.86,ALAB)
  for j in range(9):slab(k,d+.139,3.6+j*3.41,.179,.048,.083,MULL)
 # Recessed metal coping.
 for i in range(13):slab(-26.7+i*4.45,d+.134,34.872,.02,.165,.23,MULL)
def gallery():
 axis(-403.98,440.56,1.288)
 # Bay lintels and deep perimeter reveal.
 panel(19.96,.022,6.94,39.80,13.9,TILE)
 slab(20,.905,13.36,39.99,1.27,1.187,WHITE,under=SHELL)
 slab(20,.945,13.939,40.012,.122,.081,ALAB,top=CHALK)
 slab(20,.193,12.645,37.27,.332,.157,SLATE)
 for x in (.81,38.8):
  slab(x,.992,6.95,1.7,1.417,13.96,WHITE)
  for z in [2.035,5.335,8.861,12.693]:panel(x,1.001,z,1.7,.018,MULL)
 for i in range(6):
  x=4.101+i*4.418
  for j in range(3):
   z=3.12+j*3.84
   reveal(x,.086,z,3.18,2.53,.227,4,style=1)
   slab(x,.68,z-1.234,3.54,.759,.167,WHITE,under=SHELL)
   grille(x,.672,z-1.11,3.373,1.017,3)
   if i>0:
    x0=x-2.17
    panel(x0,.054,z,.462,2.64,SLATE)
    panel(x0,.079,z+.053,.343,2.48,DOOR)
    for s in (-1,1):slab(x0+s*.209,.121,z,.054,.093,2.655,SILVER)
    for q in (-1.208,0.242,1.25):slab(x0,.13,z+q,.444,.07,.054,RAIL)
    if j==0 and i in (2,4,5):
     for dx in (-.514,.345):
      e=x0+dx
      slab(e,.64,z-.836,.777,.48,.542,ALAB)
      panel(e,.651,z-.832,.61,.42,MULL)
      for k in range(7):panel(e,.66,z-.995+k*.057,.593,.029,SILVER)
 # Real canopy over etched green glazing, with brushed aluminium framing, 
 # channel gutters, point supports and a discrete plaque on the right post.
 for k in range(8):
  x=26.963+k*1.407
  for j in range(4):
   z=5.585+(j+.5)*1.717
   panel(x,.343,z,1.402,1.713,offset(CURTAIN,r(-8,12)))
  slab(x-.693,.424,9.015,.062,.116,6.818,STEEL)
 for j in range(5):
  slab(31.885,.437,5.585+j*1.717,11.23,.148,.053,MULL)
 slab(31.883,.506,12.476,11.33,.267,.223,ALAB)
 for i in range(8):
  x=26.963+i*1.407
  panel(x,.338,3.309,1.406,4.154,offset(DOOR,r(-10.,8.)))
  slab(x-.693,.414,3.29,.079,.151,4.151,STEEL)
 slab(31.883,.435,4.421,11.29,.148,.068,MULL)
 for x in (29.800,34.42):
  slab(x,.965,2.848,.23,.723,3.357,WHITE)
 slab(32.11,.968,4.423,4.873,.634,.234,WHITE)
 for j in range(4):
  x=30.465+1.091*j
  panel(x,.426,2.793,1.079,2.93,(39,5,-3,1))
  for dir in (-1,1):slab(x+.527*dir,.497,2.793,.053,.077,3.017,SILVER)
  for z in (1.347,2.348,4.239):slab(x,.501,z,1.05,.067,.063,RAIL)
  slab(x+(.427 if j%2==0 else -.427),.614,2.485,.031,.047,.914,BRIGHT)
 for i in range(8):
  x=26.963+1.407*i
  slab(x,3.096,5.297,1.403,2.714,.093,(94,9,-9,3),under=(78,8,-7,3))
  slab(x-.686,3.107,5.173,.067,2.782,.164,STEEL)
  slab(x-.686,3.133,5.204,.105,.114,.222,SILVER)
 slab(31.886,3.147,5.248,11.349,.084,.142,(100,5,-4,2))
 slab(31.886,3.152,5.327,11.339,.09,.042,RAIL)
 # The institutional plaque is too small for a reliable inscription, so
 # its border and dark red backing are carried without invented text.
 slab(38.784,1.04,3.872,.994,.08,.881,(94,-12,20,4))
 panel(38.784,1.06,3.872,.913,.793,(77,-9,22,4))
 for t in range(24):
  a=pi*t/12
  panel(38.784+.161*cos(a),1.069,3.881+.158*sin(a),.033,.033,(165,-26,6,2))
 for k in range(6):
  slab(25.,1.374+k*.29,1.158-k*.161,24.285,.327,.052,ALAB,top=WHITE)
def rotunda():
 # Long continuous arc of the lecture hall unwrapped in metres.
 X0,Y0=-392.6,491.14
 def shell(r,a,b,z1,z2,m,n=None):
  if n is None:n=max(1,int(98*(b-a)/(2*pi)+1))
  def u(t,z):return X0+r*sin(t),Y0-r*cos(t),z
  for i in range(n):
   left=a+(b-a)*i/n;right=a+(b-a)*(i+1)/n
   face(u(left,z1),u(right,z1),u(right,z2),u(left,z2),m,r*(right-left),z2-z1)
 def band(r,a,b,z,h,m):shell(r,a,b,z,z+h,m)
 def lip(ri,ro,z,m,a=-1.02,b=1.84):
  n=76
  for i in range(n):
   t=a+(b-a)*i/n;v=a+(b-a)*(i+1)/n
   def c(r,l):return X0+r*sin(l),Y0-r*cos(l),z
   face(c(ri,t),c(ri,v),c(ro,v),c(ro,t),m,(ro+ri)*.5*(v-t),ro-ri)
 a,b=-1.02,1.84
 # Uninterrupted horizontal clerestory glazing, with a thin dark recessed
 # shadow at the lower edges and set-back roof lantern.
 for r0,z,h,m in [(10.815,0,.595,GREY),(10.861,2.573,.516,WHITE),
                   (10.896,4.322,.887,CHALK),(10.916,11.293,2.498,CHALK),
                   (10.904,14.411,1.6,WHITE),(12.631,17.47,.204,ALAB),
                   (12.648,17.68,.052,SILVER)]:
  band(r0,a,b,z,h,m)
  band(r0+.015,a,b,z+.017,.036,offset(m,-31))
  if r0<11:lip(10.51,r0,z,SHELL)
 lip(9.78,12.61,17.466,SHELL)
 for r0,z in [(10.94,11.34),(10.973,12.95),(10.929,15.827),(10.934,5.10)]:
  band(r0,a,b,z,.029,ALAB)
  band(r0,a,b,z-.043,.038,GREY)
 for i in range(-10,19):
  t=i*pi/30;u=t+pi/30
  axis(X0,Y0,t)
  for r0,l,h in [(10.623,.594,1.979),(10.619,3.090,1.23),(10.718,13.791,.62),(9.8,15.993,1.477)]:
   band(r0,t,u,l,h,offset(CURTAIN,r(-8,7)))
   slab(0,r0+.058,l+h*.5,.078,.127,h+.018,RAIL)
   slab(0,r0+.068,l+h*.5,.022,.041,h,BRIGHT)
   if l<5:band(r0+.046,t,u,l+.72*h,.051,RAIL)
  if i%5==0:
   slab(0,10.195,16.713,.312,.493,1.627,CHALK,sides=ALAB)
  if i%6==0:
   slab(0,10.916,1.537,.154,.308,2.461,ALAB)
 # Courtyard bay, flanked by smooth rounded end walls. Two glazed levels
 # with alternating shades, recessed sash and intermediate horizontal belt.
 for left,right in [(a,-.483),(.508,.834),(1.598,b)]:
  shell(10.888,left,right,5.206,11.294,CHALK)
  for t in (left,right):
   axis(X0,Y0,t);slab(0,10.91,8.24,.126,.452,6.109,ALAB,sides=SHELL)
 for left,right,n in [(-.483,.508,9),(.834,1.598,7)]:
  for j in range(n):
   t=left+(right-left)*j/n;u=left+(right-left)*(j+1)/n;mid=(t+u)*.5
   axis(X0,Y0,t)
   major=(j in (3,6) and n==9) or (j==3 and n==7)
   slab(0,10.868 if major else 10.711,8.255,.261 if major else .071,.42 if major else .226,6.158,CHALK if major else RAIL,sides=SHELL)
   for z,h in [(5.203,1.656),(8.356,2.943)]:
    m=offset(CURTAIN,r(-12.,13.))
    shell(10.512,t,u,z,z+h,m)
    frac=r(0,1)
    if frac<.45:
     shell(10.527,t+.001,u-.001,z+h*r(.18,.82),z+h,(r(92.,144.),1,-2.5,5))
    for q in (z+.055,z+.53*h,z+.81*h,z+h-.031):
     band(10.607,t,u,q-.029,.056,RAIL)
     if q>z+.07:band(10.612,t,u,q-.058,.028,STEEL)
    band(10.768,t,u,z,.109,WHITE)
    axis(X0,Y0,mid)
    slab(0,10.615,z+h*.5,.041,.062,h,RAIL)
    if z>7 and j in (0,2,5,7):slab(0,10.682,z+h*.5,.031,.127,h*.8,STEEL)
    if z<7:continue
    for k in range(4):
     band(11.026,t,u,z+.334+.224*k,.031,SILVER)
    slab(0,11.043,z+.494,.037,.049,1.01,SILVER)
    slab(0,11.034,z+.055,.068,.466,.052,SILVER)
   shell(10.893,t,u,6.857,8.36,WHITE)
   lip(10.493,10.889,6.858,SHELL,t,u)
  axis(X0,Y0,right);slab(0,10.906,8.271,.172,.499,6.138,WHITE,sides=SHELL)
 for i in range(-5,10):
  axis(X0,Y0,i*.208);slab(0,10.938,14.104,.064,.296,.633,ALAB)
def main():
 tower();gallery();rotunda()
 a=np.asarray(mesh,dtype=np.float32);print(a.shape)
 np.save(root/'facade.npy',a)
if __name__=='__main__':main()
