"""Tall dawn redwood. Dimensions in metres."""
from random import Random
from math import sin,cos,pi
from geo import col,tube,quad
from leafdetail import mix,fan,off,tint

def twig(p,q,w,v,color):
    # Open triangular twigs meet at a common endpoint, no buried caps.
    x,y,z=p;X,Y,Z=q
    a=(x+w,y,z);b=(x-w*.5,y+w*.866,z-w*.42);c=(x-w*.5,y-w*.866,z+w*.42)
    A=(X+v,Y,Z);B=(X-v*.5,Y+v*.866,Z-v*.42);C=(X-v*.5,Y-v*.866,Z+v*.42)
    quad(a,b,B,A,color);quad(b,c,C,B,color);quad(c,a,A,C,color)

def feathers(H,spread=None,low=None):
    # Open-grown crowns in the auditorium court and younger, tighter trees
    # on the river. The first live boughs start above a long exposed trunk.
    court=spread is not None
    g=Random(int(H*18210));r=g.uniform
    D=spread*r(.91,1.08) if court else H*r(.132,.159)
    clear=max(low or 0,H*(r(.26,.345) if court else r(.213,.299)))
    bark='624134'
    radius=H*r(.0137,.0167)
    lean=r(0,6.283);twist=r(.09,.36)
    def axis(h):return off((0,0,0),lean+.16*sin(h*.57),twist*(h/H)**1.74,h)
    for a,b,j,k in ((0,.06,1.48,.98),(.06,.26,.98,.799),(.26,.56,.799,.624),(.56,.82,.624,.34),(.82,1,.34,.028)):
        tube(axis(a*H),axis(b*H),radius*j,bark,11,radius*k)
    for j in range(13):
        az=j*2*pi/13+r(-.071,.071)
        p=off(axis(.027),az,radius*r(1.36,2.45),0)
        q=off(axis(1.07),az+.084,radius*.962,0)
        t=off(axis(.27*H),az-.113,radius*.77,0)
        c=g.choice(('65402e','6e4931','5e392d','775139','674437','543a30'))
        tube(p,q,radius*r(.27,.49),c,4,radius*.136)
        tube(q,t,radius*.145,c,4,.012)
    # Broken lower limbs cast narrow contact shadows on the bark.
    for i in range(9):
        az=i*2.4;h=clear*r(.55,1.26);p=axis(h)
        q=off(p,az,r(.22,.59),r(.016,.25))
        twig(p,q,.048,.032,bark)
    n=g.randint(84,97) if court else g.randint(62,70)
    # Opposite boughs are staggered, with gaps in the lower crown.
    # Long vertical shoots rise from old limbs rather than forming plates.
    # Cool summer canopy. Muted, deep older rachises with brighter yellow-green new tips.
    shades=('556f42','607f48','688347','526d3e','5f8142','547549','698d4b','628641')
    for i in range(n):
        a=i*2.39996+r(-.43,.43)
        t=(i+r(.12,.92))/n
        h=clear+t*(H-clear)
        p=axis(h)
        f=sin(pi*(.075+.92*t))**.49
        w=D*r(.62,1.18)*(.25+.77*f)*(1.-.57*t**1.64)
        if i<12 and i%3==1:w*=r(.32,.79)
        rise=w*r(.192,.73)+t**3*r(.20,.98)
        q=off(p,a,w*.44,rise*.595)
        m=off(q,a+r(-.22,.22),w*.32,rise*r(.08,.39))
        end=off(m,a+r(-.36,.36),w*.24,rise*r(-.13,.336))
        coat=g.choice(('5b3d2b','6e4631','63452e'))
        thick=.012+.015*w
        twig(p,q,thick,.68*thick,coat)
        twig(q,m,.68*thick,.33*thick,coat)
        twig(m,end,.33*thick,.005,'835032')
        leaf=col(g.choice(shades))
        lum=.925+.168*t
        for j in range(7):
            u=.13+j*.134+r(-.028,.028)
            b=mix(p,q,u/.44) if u<.44 else mix(q,m,(u-.44)/.32) if u<.76 else mix(m,end,(u-.76)/.24)
            for side in (1,-1):
                az=a+side*r(.52,1.29)
                v=(.14+w*r(.16,.375))*(1.14-.29*u)*(1-.25*t*t)
                dz=v*(r(-.418,.908)+t*.31)
                tip=off(b,az,v,dz)
                if court:twig(b,tip,.011,.0029,'784a2d')
                fan(b,az,r(-.517,.81)+t*.18,v*1.28,v*r(.72,1.04),tint(leaf,lum*r(.73,1.27)),3,g,False)
                if not court and j in (1,3):continue
                anchor=mix(b,tip,.46)
                fan(anchor,az+r(-.96,.93),r(-1.14,.73),v*1.09,v*.718,tint(leaf,lum*r(.85,1.22)),3,g,False)
                if court and j%2:
                    # Lighter extension needles rise above the drooping base of the shoot.
                    fan(mix(b,tip,.76),az+r(-.29,.34),r(-.52,.72),v*.7,v*.528,tint(leaf,lum*r(.95,1.23)),3,g,True)
                if court or j==2:
                    fan(anchor,az+side*r(.93,1.81),r(.22,1.37),v*.99,v*.614,tint(leaf,lum*r(.77,1.19)),3,g,False)
        fan(end,a,r(.016,1.28),.319+.141*w,.221+.096*w,tint(leaf,1.129),3,g,False)
