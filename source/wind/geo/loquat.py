"""Eriobotrya japonica. Deterministic, actual 3D leaves with a leathery
fold, asymmetric obovate margins, arched midrib and drooping acuminate tips.
No view-dependent billboard levels. Emit into the same soup as garden().
"""
from random import Random
from math import sin, cos, sqrt, pi
import numpy as np
import geo
from geo import tube
from leafdetail import off,mix

def loquat(x,y,h,r,seed):
    state=Random(int(seed)); u=state.uniform; pick=state.choice
    bark=('705748','665449','614c41','695446','76604d')
    # A low, branching bole. The main leading shoot is intentionally crooked.
    a=u(0,2*pi)
    foot=(x,y,.166); waist=off(foot,a,.058,.487)
    fork=off(waist,a+1,.097,.507)
    stem=off(fork,a-.42,.18,h*.32-fork[2]+.16)
    upper=off(stem,a+1.45,.155,h*.52-stem[2])
    rad=.018*h+.025
    for j,(p,q,s,t) in enumerate(((foot,waist,1.35,1.02),(waist,fork,1.03,.91),(fork,stem,.87,.68),(stem,upper,.68,.45))):
        tube(p,q,s*rad,pick(bark),10,t*rad)
    for i in range(6):
        ang=a+1.05*i+u(-.35,.35)
        tube(mix(foot,waist,u(.56,.84)),off(foot,ang,u(.24,.43),.091),rad*.421,pick(bark),5,.022)
    shoots=[]
    # Branch architecture: broad rising lateral whorls and a broken top.
    for i in range(13):
        angle=a+i*2.399963+u(-.33,.33)
        t=i/12.
        if i<5: origin=mix(fork,stem,.028+i*.186)
        elif i<9: origin=mix(stem,upper,.12+(i-5)*.27)
        else: origin=upper
        height=h*(.43+.451*t+u(-.048,.042))
        span=r*(u(.53,.75) if i<7 else u(.48,.70)*(1.-(i-6)*.122))
        # Branches turn back toward the light above the elbow.
        elbow=off(origin,angle+u(-.48,.48),span*.48,(height-origin[2])*u(.37,.62))
        term=off(elbow,angle,span*.54,height-elbow[2])
        thick=rad*u(.245,.405)
        tube(origin,elbow,thick,pick(bark),6,.61*thick)
        tube(elbow,term,.624*thick,pick(bark),5,.015)
        for j in range(9):
            theta=angle+(-1 if j%2 else 1)*u(.39,1.89)
            s=.08+.114*j
            F=mix(elbow,term,s)
            E=off(F,theta,r*u(.095,.244),h*u(.015,.109))
            tube(F,E,u(.013,.019),pick(bark),4,.007)
            n=max(4,round(1.38*r+u(.7,2.46)))
            for d in range(n):
                phi=theta+d*2.4+u(-.35,.35)
                H=mix(F,E,.34+.66*d/(n-1))
                T=off(H,phi,r*u(.038,.174),u(-.22,.45))
                # Avoid the underside of the porch along y=857.38.
                tube(H,T,.0076,pick(('746748','625441','6c5b40')),3,.004)
                shoots.append((T,phi))
    # Leaf rosettes on terminal buds. Outer leaves arch down, young
    # copper-green leaves are smaller and held upright.
    m=len(shoots)
    rng=np.random.default_rng(int(seed)+17486)
    S=np.asarray([p for p,a in shoots]); angle=np.array([a for p,a in shoots])
    groups=rng.integers(8,13,m)
    bud=np.repeat(np.arange(m),groups)
    n=len(bud)
    j=np.arange(n)-np.repeat(np.cumsum(groups)-groups,groups)
    f=j/(groups[bud]-1)
    rand=lambda l,b:rng.uniform(l,b,n)
    ang=angle[bud]+2.4*j+rand(-.39,.39)
    phi=-.49+1.57*f+rand(-.32,.22)
    size=rand(.225,.326)*(1.034-.272*f**4)
    width=size*rand(.288,.431)*.5
    ca=np.cos(ang);sa=np.sin(ang);cp=np.cos(phi);sp=np.sin(phi)
    root=S[bud].copy()
    root[:,2]+=.081*f-.061
    axis=np.stack((ca*cp,sa*cp,sp),1)
    cross=np.stack((-sa,ca,rand(-.38,.38)),1)
    P=root+axis*size[:,None]
    curl=rand(.128,.361)*size
    P[:,2]-=curl
    Q=root+axis*(.357*size)[:,None]
    Q[:,2]-=curl*.041
    R=root+axis*(.704*size)[:,None]
    R[:,2]-=curl*.322
    L=cross*width[:,None]
    # Irregular edges taper rapidly at the distal end. Keep the ridge
    # in relief at close range; no flickering overlaid vein strips.
    mid=root+axis*(.553*size)[:,None]
    mid[:,2]+=width*rand(.019,.23)-curl*.156
    area=np.stack((root,Q-L*rand(.64,.94)[:,None],R-L*rand(.88,1.1)[:,None],P,
                   R+L*rand(.86,1.12)[:,None],Q+L*rand(.63,.91)[:,None],mid),axis=1)
    idx=np.array([[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6]])
    out=np.empty((n,6,3,9),'f4')
    out[:,:,:,:3]=area[:,idx,:]
    leaf=np.array([[66,99,49],[69,103,47],[74,109,53],[53,92,48],[76,112,58],[62,106,55],[78,110,48]])
    colors=leaf[rng.integers(0,len(leaf),m)[bud]].astype(float)
    new=(f>.86)&(rand(0,1)<.57)
    colors[new]+=np.array([28,23,1])
    gain=(.839+.27*root[:,2]/h)*rand(.84,1.175)
    out[:,:,:,3:6]=(colors*gain[:,None]/255)[:,None,None,:]*np.array([.893,.945,.949,1.06,1.,.974])[None,:,None,None]
    # Constant UV at the centre of a solid alpha island in foliage.png.
    # Material 9 receives light/ambient occlusion just like the other trees.
    out[:,:,:,6:]=[9.,.545,.44043]
    geo.vertices.frombytes(out.tobytes())
