from pathlib import Path
import os,sys,time
sys.path.insert(0,os.environ['X'])
from selection import *
import common as c,deliver45,qa45 as q
Y=Path(__file__).resolve().parent
os.chdir(Y)
sys.path.insert(0,str(Y))
import banner48
q.mobile=Y/'out/hd';q.audit=Y/'audit';q.samples=Y/'stills'
q.markers=[220,247,271,290,304,328,346,357,369,384,403,427,450,473]
for path in [q.mobile,q.audit,q.samples,Y/'out/4k']:path.mkdir(exist_ok=True,parents=True)
def produce(lst=(120,240,320,360)):
 if any(i not in (120,240,320,360) for i in lst):raise ValueError('Expected an opening banner segment.')
 start=time.monotonic()
 deliver45.setup(any(k<1000 for k in lst),False)
 os.chdir(Y)
 for a in lst:
  b=320 if a==240 else 360 if a==320 else a+120;dst=run.part(Y/'out/4k',a,b)
  if run.good(dst) and not os.getenv('REPEAT'):
   if not q.done(dst,a,b):q.review(dst,a,b)
   continue
  z=np.loadtxt(D/'audit'/('%04d.txt'%a))
  print('Begin',a,b,run.ENC[run.ENC.index('-preset')+1])
  def stream():
   record=[]
   for k,buf in enumerate(raw(source(a,b),0,b-a),a):
    before=buf[:2160:6,::6].copy()
    deliver45.frame(k,buf,'l' in targets(a,b),False)
    lum=buf[:2160:6,::6].copy()
    err=np.abs(lum.mean()-z[k-a,3])
    if err>.08:print('warning: baseline',k,err)
    if a<1000:
     n=banner48.apply(k,buf)
     n=0
    diff=cv2.absdiff(lum,buf[:2160:6,::6])
    record.append((k,n,err,lum.mean(),buf[:2160:6,::6].mean(),diff.mean(),diff.max(),np.count_nonzero(diff)))
    if k%10==0:print(k,round(time.monotonic()-start,1),round(diff.mean(),3),n,flush=True)
    yield buf
   np.savetxt(Y/'audit'/('changes%d.txt'%a),record,fmt='%d %d %.6f %.5f %.5f %.5f %d %d')
  run.encode(dst,b-a,stream())
  print('encoded',a,dst.stat().st_size,round(time.monotonic()-start,1))
  q.review(dst,a,b)
