# outlines of the volume model of MOR 693 (Bates et al. 2009, fig. 2) in side, top and front view; writes work_skel/outlines_bates.json and an overlay
import numpy as np, json
from PIL import Image, ImageDraw
from skimage import measure
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; W=EV+'work_skel/bates/'
z=np.load(W+'masks.npz'); im=Image.open(W+'b-000.png').convert('RGB'); d=ImageDraw.Draw(im); out={}
def line(m,tol): c=max(measure.find_contours(np.pad(m,1).astype(float),0.5),key=len)-1; c=np.c_[c[:,1],c[:,0]]; return measure.approximate_polygon(c,tol)[:-1]
top=z['top']; ys=np.where(top.any(1))[0]
rows=[np.where(top[:,x])[0] for x in range(top.shape[1])]; mid=np.median([(r.min()+r.max())/2 for r in rows if len(r)>8 and len(r)<140])
fr=z['front']; fc=[np.where(fr[y])[0] for y in range(fr.shape[0])]; fm=np.median([(r.min()+r.max())/2 for r in fc if len(r)>20])
for n,m,sc,ox,oy,t in(('side',z['side'],5.60,855,215,1.0),('top',top,5.675,855,mid,1.0),('front',fr,3.32,fm,None,1.0)):
    p=line(m,t); oy=np.where(m.any(1))[0].max() if oy is None else oy
    out['MOR693_volume_model_'+n]=dict(points=np.round(np.c_[(p[:,0]-ox)*sc,(oy-p[:,1])*sc],0).tolist(),mm_per_px=sc,origin_px=[float(ox),float(oy)]); q=[tuple(v) for v in p]; d.line(q+[q[0]],fill=(255,0,0),width=2); print(n,len(p),'origin',ox,oy)
json.dump(out,open(W+'../outlines_bates.json','w')); im.save(W+'ov_bates.png'); print(im.size)
