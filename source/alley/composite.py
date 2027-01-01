"""V46 and V50 courtyard compositing, native UHD I420, absolute frame numbers.

No camera or V45 setup here. Supply a V43 base for 4920:5040 and V42 for
5040:5400, plus a callback roof(k, buf) implementing the weighted V45 sky pass.
"""
from pathlib import Path
import subprocess as sp
import numpy as np
from . import piazza, piazza46, patch46, test as patch50

CLEAN=Path(__file__).resolve().parent/'clean'
SEGMENTS=((5030,5080),(5080,5120),(5120,5160))
SHAPE=(3240,3840)
SIZE=SHAPE[0]*SHAPE[1]

def iter_clean(a,b,clean_dir=CLEAN):
    """Yield only the plates needed in [a,b), in order. Never seeks into a GOP."""
    if b<a: raise ValueError('expected start <= end')
    for lo,hi in SEGMENTS:
        start,stop=max(a,lo),min(b,hi)
        if stop<=start:continue
        path=Path(clean_dir)/(str(lo)+'.mkv')
        if not path.is_file():raise FileNotFoundError(path)
        args=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1',
              '-i',str(path),'-map','0:v:0','-frames:v',str(stop-lo),'-fps_mode','passthrough',
              '-pix_fmt','yuv420p','-c:v','rawvideo','-threads:v','1','-f','rawvideo','pipe:1']
        with sp.Popen(args,stdout=sp.PIPE) as src:
            try:
                for k in range(lo,stop):
                    buf=bytearray(SIZE)
                    n=src.stdout.readinto(buf)
                    if n!=SIZE:raise RuntimeError(f'{path} frame {k} read {n} bytes, expected {SIZE}')
                    if k>=start:yield np.frombuffer(buf,np.uint8).reshape(SHAPE)
                if src.wait():raise RuntimeError(f'plate decode failed for {path}')
            finally:
                if src.poll() is None:src.terminate()

def needs_roof(k):
    return 5051<=k<5295 or 5376<=k<5400

def frame_ok(buf):
    return isinstance(buf,np.ndarray) and buf.dtype==np.uint8 and buf.shape==SHAPE and buf.flags.c_contiguous

def apply(k,buf,clear=None,roof=None):
    """Alter buf in place and return it. No changes outside [4920,5400)."""
    if not 4920<=k<5400:return buf
    if not frame_ok(buf) or not buf.flags.writeable:raise ValueError('expected writable UHD I420 [3240,3840] uint8')
    if needs_roof(k) and not callable(roof):raise ValueError(f'missing roof(k,buf) for {k}')
    if 5030<=k<5160:
        if not frame_ok(clear):raise ValueError(f'missing or invalid clear frame for {k}')
        (patch46 if k<5040 else patch50).patch(k,buf,clear)
    if needs_roof(k):roof(k,buf)
    if k<5280:(piazza46 if k<5040 else piazza).apply(k,buf)
    return buf
