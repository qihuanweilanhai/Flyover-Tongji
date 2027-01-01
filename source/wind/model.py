from pathlib import Path
import sys,os,numpy as np
root=Path(__file__).resolve().parent
B=Path(os.environ['C'])/'flight25'
sys.path.insert(0,str(B))
import geo
from geo import box,tube,quad,place,cyl,col,tri
from leafdetail import off,fan,mix,tint
from random import Random
from math import pi,cos,sin,sqrt
# Along the service lane. Keep the stagger visible at canopy level.
sys.path.insert(0,str(root/'geo'))
from metasequoia import feathers
from loquat import loquat
# The laboratory wall in this model advances slightly to the east as y increases.
# Keep an unplanted interval at its projecting canopy. No pits in the through route.
row=[(-117.12+.0205*(y-786),y,h,r) for y,h,r in [
(792.6,15.37,1.97),(798.4,18.24,2.02),(803.3,15.82,1.99),
(813.1,16.36,2.17),(818.4,19.34,2.18),(824.8,18.28,2.06),(829.7,16.59,2.12),(834.1,15.76,1.93)]]
from planting import landscape,loquats,trees
def garden():
 landscape(row)
 from vehicles import fleet
 fleet()
def occluders(ar):
 v=[]
 for t in range(0,len(ar),200000):
  b=ar[t:t+200000,:,:3]
  l=b.min(1);h=b.max(1)
  m=(l[:,0]<-55)&(h[:,0]>-270)&(l[:,1]<910)&(h[:,1]>580)&(l[:,2]<66)&(h[:,2]>0.036)
  v.extend((np.where(m)[0]+t).tolist())
 return np.array(v,'i4')
def build(ar, ids=None):
 if ids is None:ids=occluders(ar)
 for a,b in [(5633712,5634862),(5821528,5821608),(8842611,8842755),(2449903,2460579),(2469819,2469947),(6076321,6076331),(2468835,2469303),(4735335,4735573),(2449663,2449699)]:
  ids=ids[(ids<a)|(ids>=b)]
 bg=ar[ids].copy()
 # The previous renderer moves visitors by these saturated distances in this shot.
 m=(bg[:,:,7]<-15)
 code=-bg[:,:,7][m].astype('i4')-16
 yaw=(code>>16)*.02454369261
 length=np.take([0.,.54,1.2,1.31,0.,0.,.29,0.],(code>>3)&7)
 bg[:,:,0][m]+=np.cos(yaw)*length
 bg[:,:,1][m]+=np.sin(yaw)*length
 return bg,foreground(ar)
def foreground(ar=None):
 # Standalone export may omit the base mesh. build(ar) keeps the registration check.
 del geo.vertices[:];garden()
 leaves=np.frombuffer(geo.vertices,'f4').copy().reshape(-1,3,9)
 # Keep the older lateral shoots inside the eaves at the edge of the west laboratory.
 # Preserve fine shoots over the roof where no conflict occurs.
 # Paving is one continuous mathematical surface at z=.115. Trees and existing curbs share it.
 del geo.vertices[:]
 quad((-119.,782.,.115),(-92.,782.,.115),(-92.,856.,.115),(-119.,856.,.115),(.7,.6,.5,21))
 quad((-122.38,856.,.115),(-93.2,856.,.115),(-93.2,859.81,.115),(-122.38,859.81,.115),(.7,.6,.5,21))
 quad((-122.42,847.,.115),(-119.,847.,.115),(-119.,856.,.115),(-122.42,856.,.115),(.7,.6,.5,21))
 # Continue the paving into the return between the two end elevations.
 quad((-92.,849.,.115),(-79.,849.,.115),(-79.,856.,.115),(-92.,856.,.115),(.7,.6,.5,21))
 quad((-93.2,856.,.115),(-79.,856.,.115),(-79.,859.81,.115),(-93.2,859.81,.115),(.7,.6,.5,21))
 quad((-95.,859.81,.115),(-79.,859.81,.115),(-79.,872.65,.115),(-95.,872.65,.115),(.7,.6,.5,21))
 slab=np.frombuffer(geo.vertices,'f4').copy().reshape(-1,3,9)
 sys.path.insert(0,str(root/'geo'))
 from wind import portico
 door=portico(ar)
 return np.concatenate((slab,door,leaves))
