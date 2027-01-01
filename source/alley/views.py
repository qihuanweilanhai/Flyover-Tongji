import piazza as p,ctypes as c,cv2,numpy as np,sys
p.ct.CDLL_orig=p.ct.CDLL
p.ct.CDLL=lambda *args:p.ct.CDLL_orig(str(p.here/'views.so'))
p.setup()
f=p.lib.inspectView
f.argtypes=[c.c_int,c.c_void_p,c.c_int,c.c_int,c.c_float,c.c_int,c.c_void_p];f.restype=None
views=[
 ((-372.28,500.06,4.30),(-374.77,492.94,-.13),.88),
 ((-374.77,499.71,3.54),(-374.77,492.8,-.2),.76),
 ((-372.91,487.04,5.06),(-374.77,494.0,.25),.77),
 ((-381.67,481.13,9.80),(-374.62,492.36,.05),.84),
 ((-374.77,490.69,.28),(-374.77,495.68,.72),.84),
]
for tag in sys.argv[2:]:
 n=int(tag);pos,aim,r=views[n];q=np.array([pos,aim],'f')
 w=int(sys.argv[1]);h=w*9//16;buf=np.empty((h,w,3),'u1')
 f(5220,q.ctypes.data,w,h,w*r,16 if w>=900 else 4,buf.ctypes.data)
 cv2.imwrite('detail%d.jpg'%n,buf,[cv2.IMWRITE_JPEG_QUALITY,95])
 print(tag,flush=True)
