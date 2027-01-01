"""Wind Engineering Hall. Five rectangular structural bays, two open horizontal screens and
a solid masonry sill below a continuous band of ground floor glazing.
Local metres from the centre of the extant shell. All features are locked
to the building, including the opaque glazed panels and four raised glyphs.
"""
import os
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw

def portico(ar=None):
    if ar is not None:
        assert abs(ar[2449807,0,1]-859.8)<.002
    faces=[];shades=[]
    inds=np.array([[0,3,2],[2,1,0],[4,5,6],[6,7,4],[0,1,5],[5,4,0],
                   [1,2,6],[6,5,1],[2,3,7],[7,6,2],[3,0,4],[4,7,3]])
    def box(a,b,f,r,z,h,c,m=0):
        assert a<b and f<r and z<h
        col=[i/255. for i in bytes.fromhex(c)]+[float(m),0.,0.]
        xyz=[(a,f,z),(b,f,z),(b,r,z),(a,r,z),(a,f,h),(b,f,h),(b,r,h),(a,r,h)]
        faces.append(xyz);shades.append(col)

    # Continuous backplate spans the projected extents of the high windows,
    # old door/steps and vertical inscription, including the oblique views.
    box(-14.751,14.751,-.352,-.014,.045,13.425,'d8d9d7')
    box(-14.70,14.70,-.503,-.335,.052,.257,'a3a39f')
    box(-14.70,14.70,-.468,-.334,.257,1.991,'cfceca')
    box(-14.71,14.71,-.521,-.352,1.968,2.052,'c0c3c2')
    box(-14.65,14.65,-.460,-.32,4.038,4.798,'d8d9d6')
    box(-14.65,14.65,-.456,-.34,4.795,9.072,'b9c9d3')
    box(-14.65,14.65,-.461,-.32,9.072,13.145,'d7d8d5')
    step=5.762
    cols=[step*(i-2.5) for i in range(6)]
    # Three-dimensional column returns, stiles, and the shadowed western edge.
    for i,x in enumerate(cols):
        box(x-.195,x+.195,-1.30,-.398,.041,13.146,'dcddd9')
        box(x-.145,x+.145,-1.317,-1.278,.306,13.114,'e1e0dc')
        box(x-.207,x+.207,-1.304,-.408,.071,.273,'b8b7ae')
        box(x-.254,x+.254,-1.532,-.359,12.958,13.183,'dee0da')
        if i in (2,3,5):
            u=x-.222
            box(u-.044,u+.044,-1.172,-1.087,.167,13.151,'9eacaf')
            for z in (.461,3.822,7.836,11.421):
                box(u-.058,u+.058,-1.203,-1.065,z,z+.062,'808d8e')
    # Original roof, behind and above this thin fascia, is left in place.
    box(-14.982,14.982,-1.564,-.021,13.135,13.421,'d8dada')
    box(-14.994,14.994,-1.618,-1.473,13.341,13.46,'f4f3ed')
    box(-14.829,14.829,-1.172,-.105,13.421,13.598,'707779')
    box(-14.983,14.983,-1.565,-1.468,13.119,13.165,'9ca4a3')

    tint=('344453','3d5361','455f6b','3a4e5c','496371','3e5365')
    def window(a,b,z,h,i,n,upper):
        # Neutral dark reveal, metal inner bars, top lights and inset panes.
        frame=('5d686d' if upper else 'a2a5a4')
        box(a-.056,b+.056,-.514,-.339,z-.058,h+.062,'424b50')
        split=h-(.586 if upper else .57)
        for j in range(n):
            x=a+j*(b-a)/n
            x1=x+(b-a)/n
            glass=tint[(j+i)%len(tint)] if upper else ('38434a','3d474d','424b52')[(j+2*i)%3]
            box(x+.015,x1-.015,-.532,-.503,z+.011,split-.019,glass,23)
            box(x+.014,x1-.014,-.532,-.503,split+.018,h-.011,
                '50616c' if upper else '454e54',23)
            if j: box(x-.024,x+.024,-.577,-.528,z,h,frame)
        for x in (a,b):
            box(x-.032,x+.032,-.597,-.508,z,h,frame)
        for zz in (z,split,h):
            box(a-.037,b+.037,-.606,-.514,zz-.023,zz+.022,frame)
        box(a-.091,b+.091,-.678,-.447,z-.106,z-.046,'d0d2cd')
    for i,(left,right) in enumerate(zip(cols,cols[1:])):
        window(left+.33,right-.33,2.079,4.071,i,4,False)
        for j in (0,1):
            center=left+step*(.273+.474*j)
            window(center-.814,center+.814,5.888,7.786,5*i+2*j,2,True)
            window(center-.775,center+.775,9.998,11.839,4*i+j+1,2,True)
        # Layered horizontal sun breakers. Transparent gaps between rails
        # reveal the recessed spandrel and give depth at oblique incidences.
        for z in (4.493,8.311):
            a,b=left+.193,right-.193
            box(a,b,-1.162,-.388,z-.137,z+.033,'b4b8b9')
            for x in (a+.129,(a+b)*.5,b-.129):
                box(x-.036,x+.036,-1.155,-1.052,z-.01,z+.963,'8c979a')
            for j in range(6):
                zz=z+.174*j
                box(a,b,-1.228,-1.097,zz,zz+.093,'e4e7e4')
    # The ground-level AC units are seen side-on. The louvres are
    # individual solids inside a muted, non-specular enamel surround.
    def ac(x,z,tall):
        h=.811 if tall else .694
        box(x-.206,x+.206,-1.054,-.461,z,z+h,'d6d7d2',24)
        box(x-.151,x+.144,-1.072,-1.038,z+.072,z+h-.064,'576266',24)
        for i in range(7):
            t=z+.091+i*(h-.19)/6
            box(x-.152,x+.143,-1.101,-1.065,t,t+.021,'a2a6a5',24)
        for i in (-1,1):
            q=x+.099*i
            box(q-.026,q+.026,-1.116,-.348,z-.069,z,'747d80',24)
        box(x+.211,x+.243,-.667,-.595,z-.16,z+h+.057,'a5aaa5',24)
    ac(cols[2]+.552,.993,False)
    ac(cols[3]+.548,.787,True)
    ac(cols[3]+.576,2.245,False)

    # Near-black raised calligraphic characters on the upper louvres.
    # Tight ink bounds per glyph. Merge successive identical runs to keep
    # the solid strokes economical. No transparent quads or z-fighting.
    fontp=Path(os.environ.get('C','.'))/'flight25/library_refs/kaishu.ttf'
    font=ImageFont.truetype(str(fontp),144)
    for cx,letter in zip((-1.284,1.498,4.176,7.075),'风工程馆'):
        pic=Image.new('L',(204,204))
        ImageDraw.Draw(pic).text((16,10),letter,font=font,fill=255,stroke_width=3,stroke_fill=255)
        pic=pic.crop(pic.getbbox())
        H,W=84,88
        mask=np.asarray(pic.resize((W,H),Image.Resampling.LANCZOS))>=116
        runs={}
        for j in range(H+1):
            row=mask[j] if j<H else np.zeros(W,bool)
            pairs=set(zip(*[iter(np.flatnonzero(np.diff(np.r_[False,row,False])).tolist())]*2))
            for a,b in list(runs):
                if (a,b) not in pairs:
                    u=runs.pop((a,b))
                    box(cx+(a/W-.5)*1.072,cx+(b/W-.5)*1.072,-1.396,-1.212,
                        9.243-.943*j/H,9.243-.943*u/H,'201e22',25)
            for pair in pairs:runs.setdefault(pair,j)
    p=np.asarray(faces,'f4')
    p[:,:,:2]+=[-108.,859.8]
    out=np.empty((len(p),12,3,9),'f4')
    out[:,:,:,:3]=p[:,inds,:]
    out[:,:,:,3:]=np.asarray(shades,'f4')[:,None,None,:]
    return out.reshape(-1,3,9)
