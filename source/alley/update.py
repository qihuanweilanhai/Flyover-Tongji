from pathlib import Path
import os,sys,time
Y=Path(__file__).resolve().parent
sys.path.insert(0,os.environ['X'])
from selection import *
import common as c,deliver45,qa45 as q
os.chdir(Y);sys.path.insert(0,str(Y))
import piazza
from test import patch
q.mobile=Y/'out/hd';q.audit=Y/'audit';q.samples=Y/'stills'
q.markers=[4991,5030,5070,5075,5084,5091,5100,5170,5188,5206,5222,5231,5244]
for path in [q.mobile,q.audit,q.samples,Y/'out/4k']:path.mkdir(exist_ok=True,parents=True)
def produce(lst):
 start=time.monotonic()
 c.init(str(D/'rich.so'));c.lib.ready();c.lib.rooftops.argtypes=[ct.c_int,ct.c_void_p,ct.c_float]
 print('ready',time.monotonic()-start,run.ENC)
 for a in lst:
  b=a+120;dst=run.part(Y/'out/4k',a,b)
  if a not in (5040,5160):continue
  def plates():
   for t,u in [(5030,5080),(5080,5120),(5120,5160)]:
    if t>=b or u<=a:continue
    yield from raw(Y/'clean'/('%s.mkv'%t),max(t,a)-t,min(u,b)-max(t,a))
  def stream():
   z=plates();record=[]
   for k,buf in enumerate(raw(source(a,b),0,120),a):
    lum=buf[:2160:8,::8].copy()
    if 5030<=k<5160:patch(k,buf,next(z))
    if sky(k):c.lib.rooftops(k,buf.ctypes.data,float(skyweight[k]))
    piazza.apply(k,buf)
    diff=cv2.absdiff(lum,buf[:2160:8,::8])
    record.append((k,lum.mean(),buf[:2160:8,::8].mean(),diff.mean(),diff.max()))
    if k%12==0:print(k,round(time.monotonic()-start,1),round(diff.mean(),2))
    yield buf
   assert next(z,None)==None
   np.savetxt(Y/'audit'/('changes%d.txt'%a),record,fmt='%d %.5f %.5f %.5f %d')
  run.encode(dst,120,stream())
  print('encoded',a,dst.stat().st_size,round(time.monotonic()-start,1))
  q.review(dst,a,b)
if __name__=='__main__':produce(list(map(int,sys.argv[1:])) or [4920,5040,5160])
