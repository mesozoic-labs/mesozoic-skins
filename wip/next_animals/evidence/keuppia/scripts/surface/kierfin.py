"""Thickness of the cuttlefish fin, Kier 1989 Plate II (bars 1 mm)."""
import numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/kier1989/'
g=np.asarray(Image.open(K+'pl2.png').convert('L')).astype(float); print(g.shape)
# bars: long runs of very dark pixels
def runs(y0,y1,x0,x1,thr=60,minlen=150):
    out=[]
    for y in range(y0,y1):
        r=g[y,x0:x1]<thr; best=0;cur=0;end=0
        for i,v in enumerate(r):
            cur=cur+1 if v else 0
            if cur>best: best=cur; end=i
        if best>=minlen: out.append((y,x0+end-best+1,x0+end,best))
    return out
for nm,box in (('a',(430,480,1200,1545)),('b',(1260,1310,1200,1545))):
    r=runs(*box); print(nm,r[:3],r[-3:],len(r))
