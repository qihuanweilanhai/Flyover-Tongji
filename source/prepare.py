"""Build a single persistent landscape from both V42 passes."""
import os,sys,importlib
from pathlib import Path
import numpy as np
dst=Path.cwd()
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'kit42'))
import engine
engine.paths('gate')
os.environ['MODULES']+=engine.PROFILES['campus'][len(engine.CORE):]
layers=[importlib.import_module(n) for n in os.environ['MODULES'].split(',') if n.endswith('42')]
import scene20,bank35,sun
from timeline import show
np.save(dst/'sun.npy',np.array([(*sun.direction(show(f/60)),show(f/60),sun.stage(show(f/60))) for f in range(7806)]))
a=bank35.trim(scene20.build(np.fromfile('world.bin',dtype='f4').reshape(-1,3,9)))
for m in layers:
    if hasattr(m,'trim'):a=m.trim(a)
np.save(dst/'world.npy',a)
print('DONE',a.shape)
for m,n in zip(*np.unique(a[:,0,6],return_counts=True)):
    b=a[a[:,0,6]==m,0]
    print(int(m),n,b[:,:3].min(0).round(1),b[:,:3].max(0).round(1),b[:,7:].min(0).round(2),b[:,7:].max(0).round(2))
