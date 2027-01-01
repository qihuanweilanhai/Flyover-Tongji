"""Apply to a pre-Wind UHD buffer, before final encoding. No subprocess launch."""
from pathlib import Path
import os,sys,importlib,numbers,time,types
import numpy as np
HERE=Path(__file__).resolve().parent
PLATES={49:(5483,5698,236,'clean'),50:(5474,5652,144,'clean50')}
OLD_SEGMENTS=((5400,5520),(5520,5640),(5640,5760),(5760,5880))
AFFECTED=((5475,5719),(5790,5827))
_PREPARED=False
# Make sibling imports unambiguous even when another scene has a bounds.py.
def _module(name):
 if __package__:return importlib.import_module('.'+name,__package__)
 key='_windpass_local'
 if key not in sys.modules:
  pkg=types.ModuleType(key)
  pkg.__package__=key;pkg.__path__=[str(HERE)]
  sys.modules[key]=pkg
 return importlib.import_module('.'+name,key)

def _bbox(version):
 return _module('bounds' if version==49 else 'bounds50').bbox

def _cache(version,k):
 return HERE/PLATES[version][3]/f'{k}.npz'

def needs(k):
 return any(lo<=k<hi for lo,hi in AFFECTED)

def _checkbuf(buf):
 if not isinstance(buf,np.ndarray) or buf.dtype!=np.uint8 or buf.size!=3840*3240 or not (buf.flags.c_contiguous and buf.flags.writeable):
  raise ValueError('Expected writable contiguous 3840x2160 I420 uint8 data')
 if buf.shape not in ((3240,3840),(12441600,)):raise ValueError('Expected I420 as (3240,3840) or flat')
 return buf.reshape(3240,3840)

def _expected(version,k):
 x,y,u,v=_bbox(version)(k,margin=88)
 return (v-y,u-x),(2,(v-y)//2,(u-x)//2)

def verify(version,begin=None,end=None):
 """Check each cache file, dimensions, dtype and compression integrity."""
 lo,hi,_,_=PLATES[version]
 a=lo if begin is None else begin
 b=hi if end is None else end
 if not lo<=a<b<=hi:raise ValueError((a,b))
 for k in range(a,b):
  path=_cache(version,k)
  ysh,csh=_expected(version,k)
  with np.load(path,allow_pickle=False) as z:
   yy=z['yy'];cc=z['cc']
   if yy.shape!=ysh or cc.shape!=csh or yy.dtype!=np.uint8 or cc.dtype!=np.uint8:
    raise ValueError(('cache mismatch',path))
 return b-a

def prepare(version,begin=None,end=None):
 """One dedicated process per version. Default to the entire production range."""
 global _PREPARED
 if _PREPARED:raise RuntimeError('Use a new process for each clean-plate version')
 lo,hi,margin,folder=PLATES[version]
 a=lo if begin is None else begin
 b=hi if end is None else end
 if not lo<=a<b<=hi:raise ValueError((a,b))
 _PREPARED=True
 root=Path(os.environ['C']).resolve()
 dest=HERE/folder;dest.mkdir(exist_ok=True)
 (HERE/'mesa').mkdir(exist_ok=True)
 os.environ.update(C=str(root),MESA_SHADER_CACHE_DIR=str(HERE/'mesa'),OMP_NUM_THREADS='2',LP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1')
 sys.path.insert(0,str(root/'kit42'))
 from_context=_module('subset').background
 bbox=_bbox(version)
 import engine
 if Path(engine.__file__).resolve()!=root/'kit42'/'engine.py':
  raise RuntimeError('Unexpected V42 engine import')
 configure=engine.configure
 def setup(job):
  ren,layers=configure(job)
  import bank35,scene20
  scene20.build=lambda a:a
  bank35.trim=lambda a:from_context(clean=version)
  return ren,layers
 engine.configure=setup
 cam=engine.Camera('campus')
 cam.r.spp=1
 class Region:
  def __init__(self,real):self.real=real
  def render(self,**args):
   x,y,w,h=region
   cam.r.ctx.scissor=(x,2160-y-h,w,h)
   try:self.real.render(**args)
   finally:cam.r.ctx.scissor=None
 for key in ('pass1','aa_pass','pass2'):setattr(cam.r,key,Region(getattr(cam.r,key)))
 import look42
 look42.mix=lambda frame:0.
 draw0=cam.draw
 region=None
 def draw(k):
  nonlocal region
  x,y,u,v=bbox(min(hi-1,max(k,lo)),margin=margin)
  region=(x,y,u-x,v-y)
  return draw0(k)
 cam.draw=draw
 start=time.monotonic()
 for k,data in enumerate(cam.frames(a,b,warm=4),a):
  x,y,u,v=bbox(k,margin=88)
  flat=data.reshape(-1)
  if flat.dtype!=np.uint8 or flat.size!=12441600:raise ValueError(('frame layout',k))
  yy=flat[:8294400].reshape(2160,3840)[y:v,x:u]
  cc=flat[8294400:].reshape(2,1080,1920)[:,y//2:v//2,x//2:u//2]
  tmp=dest/f't{k}.npz'
  np.savez_compressed(tmp,yy=yy,cc=cc)
  tmp.replace(_cache(version,k))
  if k%5==0 or k in (a,b-1):print('clean',version,k,round(time.monotonic()-start,2),round(float(yy.mean()),4),flush=True)
 return verify(version,a,b)

def warmup(version=50):
 """Only load the Embree tracer for the requested foreground."""
 if version not in PLATES:raise ValueError(version)
 _module('lane' if version==50 else 'lane49').setup()

def apply(k,buf):
 """Patch the input in place. Return foreground hit count (excluding tree erasure)."""
 if _PREPARED:raise RuntimeError('Composite in a fresh process')
 if not isinstance(k,numbers.Integral):raise ValueError('k must be an integer frame index')
 k=int(k)
 if not needs(k):return 0
 b=_checkbuf(buf)
 if k<5760:
  for version in (49,50):
   lo,hi,_,_=PLATES[version]
   if lo<=k<hi and not _cache(version,k).is_file():raise FileNotFoundError(_cache(version,k))
  active=_module('lane')
  active.setup()
  _module('restore').patch(k,b)
 else:
  active=_module('lane49')
 return active.apply(k,b,4)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('stage',choices=['prepare','verify'])
 p.add_argument('version',type=int,choices=[49,50])
 p.add_argument('--begin',type=int)
 p.add_argument('--end',type=int)
 args=p.parse_args()
 print((prepare if args.stage=='prepare' else verify)(args.version,args.begin,args.end))
