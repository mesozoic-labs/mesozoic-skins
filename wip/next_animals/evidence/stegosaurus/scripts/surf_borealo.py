# ground scales of Borealopelta TMP 2011.033.0001 read as ellipses on Brown et al. 2017 (Current Biology) fig. 2 D and G; px of the crops made at 600 dpi
import numpy as np, json
from PIL import Image,ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'; F='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/figures/'
S=dict(
 D=('bcb_D.png',1.98*2.4,'neck, between two bands of armour',[ # cx,cy,width,height,angle of the width axis, row
  (120,935,118,150,0,'touch'),(162,1080,78,104,0,'touch'),(175,1230,82,122,0,'touch'),(160,1375,96,120,0,'touch'),(272,545,54,112,8,'touch'),(238,672,68,104,12,'touch'),(268,410,54,86,0,'touch'),
  (304,680,52,58,0,'far'),(312,612,44,62,10,'far'),(332,540,44,62,10,'far'),(322,432,48,44,0,'far'),(329,322,50,50,0,'far'),(316,376,40,62,-15,'far'),(262,800,48,74,20,'far'),(209,970,48,88,8,'far'),(222,1050,34,74,0,'far'),(215,875,56,72,15,'far'),(406,502,38,44,0,'far'),(396,566,24,74,8,'far'),(382,625,28,56,18,'far')]),
 G=('bcb_G.png',4.38*3,'forearm, field of small scales',[
  (456,557,82,58,-30,'field'),(384,640,74,100,20,'field'),(320,756,90,94,0,'field'),(215,792,92,92,0,'field'),(490,693,72,80,0,'field'),(668,660,150,104,15,'field'),(622,518,82,66,0,'field'),(456,120,80,92,0,'field'),(518,190,100,50,5,'field'),(545,505,60,44,-15,'field'),(585,745,100,72,20,'field'),(205,1000,120,260,15,'field')]),
 G2=('bcb_G2.png',4.38*2.6,'forearm, beside the armour',[
  (632,602,205,330,20,'touch'),(398,832,262,262,0,'touch'),(568,922,340,150,-32,'touch'),(955,470,372,250,0,'touch'),(792,262,128,320,15,'touch'),(748,612,90,150,0,'far'),(905,640,150,120,0,'far')]))
out={}
for k,(f,ppm,where,E) in S.items():
    im=Image.open(W+f).convert('RGB'); d=ImageDraw.Draw(im); L=[]
    for cx,cy,w,h,a,row in E:
        t=np.linspace(0,2*np.pi,60); a_=np.radians(a); x=w/2*np.cos(t); y=h/2*np.sin(t); P=np.c_[cx+x*np.cos(a_)-y*np.sin(a_),cy+x*np.sin(a_)+y*np.cos(a_)]
        d.line([tuple(p) for p in P],fill=(255,40,40) if row!='far' else (40,220,255),width=3); L.append((round(max(w,h)/ppm,1),round(min(w,h)/ppm,1),row))
    im.save(F+'overlay_borealopelta_scales_%s.png'%k); out[k]=dict(where=where,scales_mm=L)
    for r in sorted({q[2] for q in L}):
        g=np.array([np.sqrt(q[0]*q[1]) for q in L if q[2]==r]); print(k,where,r,len(g),'geometric mean size: median %.1f range %.1f-%.1f'%(np.median(g),g.min(),g.max()),'long %.1f-%.1f short %.1f-%.1f'%(min(q[0] for q in L if q[2]==r),max(q[0] for q in L if q[2]==r),min(q[1] for q in L if q[2]==r),max(q[1] for q in L if q[2]==r)))
json.dump(out,open(W+'borealopelta_scales.json','w'))
